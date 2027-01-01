import json
from pathlib import Path
from typing import Any

import pytest

from learning_curve.concept import write_concept
from learning_curve.models import Concept
from learning_curve.notes import main
from tests.test_code import commit_file
from tests.test_models import CONCEPT_GOOD


def seed_transcript(root: Path) -> None:
    """Seed a 48-line transcript for `abc-123`: every line 1-48 is an entry marker."""
    transcripts = root / ".lc-course" / "transcripts"
    transcripts.mkdir(parents=True)
    entries = [{"type": "user", "message": {"content": f"m{n}"}} for n in range(1, 49)]
    (transcripts / "abc-123.jsonl").write_text("\n".join(map(json.dumps, entries)) + "\n")


def run(
    root: Path, payload: list[dict[str, Any]], session: str = "abc-123", check: bool = False
) -> int:
    """Seed a 48-line transcript for `abc-123`, write `payload` to a file, run the CLI."""
    seed_transcript(root)
    file = root / "payload.json"
    file.write_text(json.dumps(payload))
    return main([str(file), "--session", session, "--root", str(root)] + ["--check"] * check)


def errors(capsys: pytest.CaptureFixture[str]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = json.loads(capsys.readouterr().out)["errors"]
    return out


def test_writes_notes_and_prints_paths(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(tmp_path, [CONCEPT_GOOD]) == 0
    note = tmp_path / ".lc-course" / "docs" / "concepts" / "lazy-versus-greedy-regex.md"
    assert capsys.readouterr().out.strip() == str(note)
    assert note.is_file()


def test_ref_outside_digest_rejected(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Fails only if the CLI passes context: without it the marker check is skipped."""
    bad = {**CONCEPT_GOOD, "sources": [{"kind": "transcript", "ref": "abc-123:L40-49"}]}
    assert run(tmp_path, [bad]) == 1
    assert "L49 is not an entry" in errors(capsys)[0]["msg"]
    assert not (tmp_path / ".lc-course" / "docs").exists()


def test_concept_without_the_session_rejected(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    pr_only = {
        **CONCEPT_GOOD,
        "session_ids": ["xyz-999"],
        "sources": [{"kind": "pr", "ref": "#42"}],
    }
    assert run(tmp_path, [CONCEPT_GOOD, pr_only]) == 1
    assert errors(capsys) == [
        {"type": "session_missing", "loc": [1, "session_ids"], "msg": "lacks 'abc-123'"}
    ]


@pytest.mark.parametrize(("session", "kind"), [("../x", "value_error"), ("nope", "io_error")])
def test_bad_or_unknown_session_rejected(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], session: str, kind: str
) -> None:
    assert run(tmp_path, [CONCEPT_GOOD], session=session) == 1
    assert errors(capsys)[0]["type"] == kind


def test_taken_slug_writes_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    other = {**CONCEPT_GOOD, "title": "Another concept"}
    taken = tmp_path / ".lc-course" / "docs" / "concepts" / "lazy-versus-greedy-regex.md"
    taken.parent.mkdir(parents=True)
    taken.write_text("old")
    assert run(tmp_path, [other, CONCEPT_GOOD]) == 1
    assert [(e["type"], e["loc"]) for e in errors(capsys)] == [("note_conflict", [1])]
    assert not (taken.parent / "another-concept.md").exists()
    assert taken.read_text() == "old"


def test_two_concepts_on_one_note_rejected(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(tmp_path, [CONCEPT_GOOD, CONCEPT_GOOD]) == 1
    assert [(e["type"], e["loc"]) for e in errors(capsys)] == [("duplicate_target", [1])]
    assert not (tmp_path / ".lc-course" / "docs").exists()


def test_update_without_misconception_keeps_it(tmp_path: Path) -> None:
    path = write_concept(Concept.model_validate(CONCEPT_GOOD), tmp_path)
    update = {**CONCEPT_GOOD, "misconception": None, "updates": "lazy-versus-greedy-regex"}
    assert run(tmp_path, [update]) == 0
    assert CONCEPT_GOOD["misconception"] in path.read_text()


def test_check_prints_paths_and_writes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(tmp_path, [CONCEPT_GOOD], check=True) == 0
    note = tmp_path / ".lc-course" / "docs" / "concepts" / "lazy-versus-greedy-regex.md"
    assert capsys.readouterr().out.strip() == str(note)
    assert not note.exists()


def test_code_only_writes_without_session(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "a.py", "1\n2\n3\n")
    code = [{"kind": "code", "ref": f"{sha}:a.py:L2-3"}]
    file = tmp_path / "payload.json"
    file.write_text(json.dumps([{**CONCEPT_GOOD, "session_ids": [], "sources": code}]))
    assert main([str(file), "--root", str(tmp_path)]) == 0


def test_transcript_ref_without_session_rejected(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = tmp_path / "payload.json"
    file.write_text(json.dumps([CONCEPT_GOOD]))
    assert main([str(file), "--root", str(tmp_path)]) == 1
    assert "L40 is not an entry" in errors(capsys)[0]["msg"]


def test_code_ref_past_end_rejected(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Fails only if the CLI passes the code context: without it the line check is skipped."""
    sha = commit_file(tmp_path, "a.py", "1\n2\n3\n")
    code = [{"kind": "code", "ref": f"{sha}:a.py:L2-4"}]
    file = tmp_path / "payload.json"
    file.write_text(json.dumps([{**CONCEPT_GOOD, "session_ids": [], "sources": code}]))
    assert main([str(file), "--root", str(tmp_path)]) == 1
    assert "has only 3 lines" in errors(capsys)[0]["msg"]
    assert not (tmp_path / ".lc-course" / "docs").exists()


def test_note_taken_after_preflight_reports_partial_write(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    second = {**CONCEPT_GOOD, "title": "Second note"}
    taken = tmp_path / ".lc-course" / "docs" / "concepts" / "second-note.md"

    def write_then_race(concept: Concept, root: Path) -> Path:
        path = write_concept(concept, root)
        taken.write_text("another session wrote this")  # lands between pre-flight and write
        return path

    monkeypatch.setattr("learning_curve.notes.write_concept", write_then_race)
    assert run(tmp_path, [CONCEPT_GOOD, second]) == 1
    [error] = errors(capsys)
    assert error["type"] == "note_conflict"
    assert error["loc"] == [1]
    assert "already written: " in error["msg"] and "lazy-versus-greedy-regex.md" in error["msg"]
    assert taken.read_text() == "another session wrote this"
