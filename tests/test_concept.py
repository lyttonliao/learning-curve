import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from learning_curve.concept import read_front, render_concept, write_concept
from learning_curve.models import Concept
from tests.test_models import CONCEPT_GOOD

AGAIN = {
    **CONCEPT_GOOD,
    "session_ids": ["def-456"],
    "sources": [{"kind": "transcript", "ref": "def-456:L7"}],
    "updates": "lazy-versus-greedy-regex",
}


def test_render_concept() -> None:
    out = render_concept(Concept.model_validate(CONCEPT_GOOD))
    assert out.startswith(
        '---\ntitle: "Lazy versus greedy regex"\nkind: "concept"\n'
        'category: "Parsing transcripts"\npart: "fundamentals"\nimportance: 6\n'
    )
    assert 'session_ids: ["abc-123"]\n' in out
    assert 'sources: [{"kind": "transcript", "ref": "abc-123:L40-48"}]' in out
    assert "## Misconception" in out


def test_write_concept_creates_note(tmp_path: Path) -> None:
    path = write_concept(Concept.model_validate(CONCEPT_GOOD), tmp_path)
    assert path == tmp_path / ".lc-course" / "docs" / "concepts" / "lazy-versus-greedy-regex.md"
    assert path.read_text(encoding="utf-8").startswith("---\ntitle:")


def test_write_concept_refuses_to_overwrite(tmp_path: Path) -> None:
    concept = Concept.model_validate(CONCEPT_GOOD)
    write_concept(concept, tmp_path)
    with pytest.raises(FileExistsError):
        write_concept(concept, tmp_path)


def test_read_front_round_trips() -> None:
    concept = Concept.model_validate(CONCEPT_GOOD)
    expected = (
        concept.session_ids,
        concept.sources,
        concept.category,
        concept.part,
        concept.rubric,
    )
    assert read_front(render_concept(concept)) == expected


@pytest.mark.parametrize("note", ["# Title\n", "---\ntitle: x\n"])
def test_read_front_rejects_note_without_front_matter(note: str) -> None:
    with pytest.raises(ValueError, match="no front matter"):
        read_front(note)


def test_doc_source_round_trips_without_nulls() -> None:
    doc = {"kind": "doc", "ref": "https://x.com/a#b", "accessed": "2026-12-17"}
    concept = Concept.model_validate({**CONCEPT_GOOD, "sources": [*CONCEPT_GOOD["sources"], doc]})
    text = render_concept(concept)
    assert "null" not in text  # a transcript source keeps its old frontmatter shape
    assert read_front(text)[1] == concept.sources


def test_write_concept_update_merges_sessions_and_sources(tmp_path: Path) -> None:
    path = write_concept(Concept.model_validate(CONCEPT_GOOD), tmp_path)
    assert write_concept(Concept.model_validate(AGAIN), tmp_path) == path
    sessions, sources, _, _, _ = read_front(path.read_text(encoding="utf-8"))
    assert sessions == ["abc-123", "def-456"]
    assert [s.ref for s in sources] == ["abc-123:L40-48", "def-456:L7"]


def test_write_concept_update_replaces_code_sources_only(tmp_path: Path) -> None:
    transcript = CONCEPT_GOOD["sources"][0]
    old, new = ({"kind": "code", "ref": f"{sha}:a.py:L1"} for sha in ("abc1234", "def5678"))
    path = write_concept(
        Concept.model_validate({**CONCEPT_GOOD, "sources": [transcript, old]}), tmp_path
    )
    write_concept(Concept.model_validate(AGAIN), tmp_path)  # brings no code: keeps the old ref
    assert old["ref"] in path.read_text()
    write_concept(Concept.model_validate({**AGAIN, "sources": [new]}), tmp_path)
    sources = read_front(path.read_text(encoding="utf-8"))[1]
    assert [s.ref for s in sources] == ["abc-123:L40-48", "def-456:L7", "def5678:a.py:L1"]


def test_write_concept_update_keeps_code_refs_into_other_files(tmp_path: Path) -> None:
    transcript = CONCEPT_GOOD["sources"][0]
    old_a, old_b, new_a = (
        {"kind": "code", "ref": ref}
        for ref in ("abc1234:a.py:L1", "abc1234:b.py:L1", "def5678:a.py:L2")
    )
    path = write_concept(
        Concept.model_validate({**CONCEPT_GOOD, "sources": [transcript, old_a, old_b]}), tmp_path
    )
    write_concept(Concept.model_validate({**AGAIN, "sources": [new_a]}), tmp_path)
    sources = read_front(path.read_text(encoding="utf-8"))[1]
    # a.py is re-cited, so its old ref goes; b.py is not, so its old ref stays
    assert [s.ref for s in sources] == ["abc-123:L40-48", "abc1234:b.py:L1", "def5678:a.py:L2"]


def test_write_concept_update_replace_code_drops_every_old_code_ref(tmp_path: Path) -> None:
    transcript = CONCEPT_GOOD["sources"][0]
    old_a, old_b, new_c = (
        {"kind": "code", "ref": ref}
        for ref in ("abc1234:a.py:L1", "abc1234:b.py:L1", "def5678:c.py:L2")
    )
    path = write_concept(
        Concept.model_validate({**CONCEPT_GOOD, "sources": [transcript, old_a, old_b]}), tmp_path
    )
    update = {**AGAIN, "sources": [new_c], "replace_code": True}
    write_concept(Concept.model_validate(update), tmp_path)
    sources = read_front(path.read_text(encoding="utf-8"))[1]
    # drift sends the note's whole code evidence: a rename (a.py to c.py) leaves no stale ref
    assert [s.ref for s in sources] == ["abc-123:L40-48", "def5678:c.py:L2"]


def test_write_concept_update_needs_existing_note(tmp_path: Path) -> None:
    concept = Concept.model_validate(AGAIN)
    with pytest.raises(FileNotFoundError):
        write_concept(concept, tmp_path)


def test_write_concept_update_keeps_misconception(tmp_path: Path) -> None:
    path = write_concept(Concept.model_validate(CONCEPT_GOOD), tmp_path)
    write_concept(Concept.model_validate({**AGAIN, "misconception": None}), tmp_path)
    assert f"## Misconception\n\n{CONCEPT_GOOD['misconception']}\n" in path.read_text()


def test_write_concept_update_replaces_misconception(tmp_path: Path) -> None:
    path = write_concept(Concept.model_validate(CONCEPT_GOOD), tmp_path)
    write_concept(Concept.model_validate({**AGAIN, "misconception": "A new one."}), tmp_path)
    text = path.read_text()
    assert "A new one." in text and CONCEPT_GOOD["misconception"] not in text


def test_write_concept_update_ignores_heading_in_code_block(tmp_path: Path) -> None:
    fenced = {"explanation": "A note shows:\n```\n## Misconception\n```", "misconception": None}
    path = write_concept(Concept.model_validate({**CONCEPT_GOOD, **fenced}), tmp_path)
    write_concept(Concept.model_validate({**AGAIN, **fenced}), tmp_path)
    assert path.read_text().count("## Misconception") == 1  # only the one in the code block


def test_write_concept_update_keeps_category(tmp_path: Path) -> None:
    write_concept(Concept.model_validate(CONCEPT_GOOD), tmp_path)
    concept = Concept.model_validate({**AGAIN, "category": "Python regex"})
    with pytest.raises(ValueError, match="category"):
        write_concept(concept, tmp_path)


def test_render_concept_stores_rubric() -> None:
    out = render_concept(Concept.model_validate(CONCEPT_GOOD))
    line = next(x for x in out.splitlines() if x.startswith("rubric:"))
    assert json.loads(line.removeprefix("rubric: ")) == CONCEPT_GOOD["rubric"]


def test_write_concept_update_keeps_part(tmp_path: Path) -> None:
    write_concept(Concept.model_validate(CONCEPT_GOOD), tmp_path)
    concept = Concept.model_validate({**AGAIN, "part": "tools"})
    with pytest.raises(ValueError, match="part"):
        write_concept(concept, tmp_path)


def test_read_front_requires_level() -> None:
    concept = Concept.model_validate(CONCEPT_GOOD)
    full = concept.rubric.model_dump()
    rubric = {k: v for k, v in full.items() if k != "level"}
    note = render_concept(concept).replace(
        json.dumps(full, ensure_ascii=False), json.dumps(rubric, ensure_ascii=False)
    )
    with pytest.raises(ValidationError):
        read_front(note)


@pytest.mark.parametrize("key", ["category", "part"])
def test_read_front_names_missing_key(key: str) -> None:
    note = render_concept(Concept.model_validate(CONCEPT_GOOD))
    note = "\n".join(x for x in note.splitlines() if not x.startswith(f"{key}: "))
    with pytest.raises(ValueError, match=key):
        read_front(note)
