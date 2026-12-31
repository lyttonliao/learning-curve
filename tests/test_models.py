from typing import Any

import pytest
from pydantic import ValidationError

from learning_curve.models import Answer, AnswerRecord, Concept, Decision, Source

GOOD: dict[str, Any] = {
    "title": "Use uv",
    "date": "2026-11-18",
    "status": "provisional",
    "context": "Need reproducible Python tooling.",
    "options_considered": [
        {"name": "uv", "summary": "Fast, lockfile built in."},
        {"name": "pip", "summary": "Ubiquitous, no lockfile."},
    ],
    "chosen": "uv",
    "tradeoffs": "Users must install uv.",
    "upgrade_trigger": "Revisit if uv install friction blocks users.",
    "source": {"kind": "transcript", "ref": "abc-123:L12"},
}


def test_good_payload_round_trips() -> None:
    # mode="json" turns `date` into its ISO string; plain model_dump() keeps a `date` object.
    assert Decision.model_validate(GOOD).model_dump(mode="json") == GOOD


@pytest.mark.parametrize("status", ["accepted", "superseded-by-0012"])
def test_no_trigger_needed_unless_provisional(status: str) -> None:
    payload = {**GOOD, "status": status}
    del payload["upgrade_trigger"]
    Decision.model_validate(payload)


def failing(payload: dict[str, Any]) -> list[tuple[tuple[int | str, ...], str]]:
    """Validate `payload`, expect failure, return (loc, msg) for each error."""
    with pytest.raises(ValidationError) as exc:
        Decision.model_validate(payload)
    return [(e["loc"], e["msg"]) for e in exc.value.errors()]


@pytest.mark.parametrize(
    ("patch", "loc", "msg"),
    [
        pytest.param({"extra": 1}, ("extra",), "", id="1-unknown-key"),
        pytest.param({"title": "    "}, ("title",), "", id="2-blank-title"),
        pytest.param({"context": " "}, ("context",), "", id="2-blank-context"),
        pytest.param({"tradeoffs": ""}, ("tradeoffs",), "", id="2-blank-tradeoffs"),
        pytest.param({"chosen": ""}, ("chosen",), "", id="2-blank-chosen"),
        pytest.param({"upgrade_trigger": " "}, ("upgrade_trigger",), "", id="2-blank-trigger"),
        pytest.param(
            {"options_considered": [{"name": " ", "summary": "s"}, GOOD["options_considered"][1]]},
            ("options_considered", 0, "name"),
            "",
            id="2-blank-option-name",
        ),
        pytest.param(
            {"source": {"kind": "pr", "ref": " "}},
            ("source", "ref"),
            "",
            id="2-blank-source-ref",
        ),
        pytest.param({"status": "superseded-by-12"}, ("status",), "", id="3-bad-status"),
        pytest.param({"status": "done"}, ("status",), "", id="3-unknown-status"),
        pytest.param(
            {"options_considered": [{"name": "uv", "summary": "s"}]},
            ("options_considered",),
            "",
            id="4-one-option",
        ),
        pytest.param(
            {"options_considered": [{"name": "uv"}, {"name": "pip"}]},
            ("options_considered", 0, "summary"),
            "",
            id="4-option-missing-summary",
        ),
        pytest.param(
            {
                "options_considered": [
                    {"name": "uv", "summary": "a"},
                    {"name": "uv", "summary": "b"},
                ],
            },
            (),
            "duplicate",
            id="4-duplicate-option-names",
        ),
        pytest.param({"chosen": "poetry"}, (), "not a valid option", id="5-chosen-not-an-option"),
        pytest.param({"chosen": "UV"}, (), "not a valid option", id="5-chosen-case-differs"),
        pytest.param(
            {"upgrade_trigger": None},
            (),
            "upgrade_trigger is required",
            id="6-provisional-no-trigger",
        ),
        pytest.param({"date": "2026-13-40"}, ("date",), "", id="8-bad-date"),
    ],
)
def test_bad_payload_rejected(patch: dict[str, Any], loc: tuple[int | str, ...], msg: str) -> None:
    # Field errors have a `loc` like ("title",); model_validator errors have loc == (),
    # so those cases match on `msg` instead. `loc` is compared as a prefix because a union
    # field like `status` appends the failing branch to it.
    errors = failing({**GOOD, **patch})
    assert any(e_loc[: len(loc)] == loc and msg in e_msg for e_loc, e_msg in errors)


@pytest.mark.parametrize(
    ("kind", "ref"),
    [
        ("transcript", "abc-123:L12"),
        ("transcript", "abc:L12-30"),
        ("transcript", "abc:L12-12"),
        ("pr", "#42"),
        ("pr", "https://github.com/o/r/pull/42"),
        ("inferred", "A1b2c3d"),
        ("inferred", "a1b2 e4f5a6b"),
        ("commit", "4b86f14"),
        ("code", "4b86f14:learning_curve/models.py:L12"),
        ("code", "4b86f14:README.md:L3-9"),
    ],
)
def test_source_good_refs(kind: str, ref: str) -> None:
    Source.model_validate({"kind": kind, "ref": ref})


@pytest.mark.parametrize(
    ("kind", "ref"),
    [
        ("transcript", "abc123"),
        ("transcript", "L12"),
        ("transcript", "abc:L12-"),
        ("transcript", "abc:L"),
        ("pr", "42"),
        ("inferred", "abc"),
        ("inferred", "hello"),
        ("inferred", "a1b2,e4f5"),
        ("commit", "hello"),
        ("code", "learning_curve/models.py:L12"),
        ("code", "4b86:models.py:L12"),
        ("code", "4b86f14:models.py"),
        ("code", "4b86f14:a:b.py:L12"),
        ("code", "4b86f14:models.py:L0"),
    ],
)
def test_source_bad_refs(kind: str, ref: str) -> None:
    with pytest.raises(ValidationError, match="not a valid"):
        Source.model_validate({"kind": kind, "ref": ref})


@pytest.mark.parametrize(
    ("kind", "ref"), [("transcript", "abc:L30-12"), ("code", "4b86f14:models.py:L30-12")]
)
def test_source_reversed_range_rejected(kind: str, ref: str) -> None:
    with pytest.raises(ValidationError, match="reversed"):
        Source.model_validate({"kind": kind, "ref": ref})


def fake_line_count(sha: str, path: str) -> int | None:
    return 20 if path == "models.py" else None


@pytest.mark.parametrize(
    ("ref", "msg"),
    [
        ("4b86f14:other.py:L1", "does not exist"),
        ("4b86f14:models.py:L21", "only 20 lines"),
        ("4b86f14:models.py:L5-21", "only 20 lines"),
    ],
)
def test_code_ref_checked_against_context(ref: str, msg: str) -> None:
    context = {"line_count": fake_line_count}
    with pytest.raises(ValidationError, match=msg):
        Source.model_validate({"kind": "code", "ref": ref}, context=context)


def test_code_ref_last_line_accepted() -> None:
    ref = "4b86f14:models.py:L5-20"
    Source.model_validate({"kind": "code", "ref": ref}, context={"line_count": fake_line_count})


def test_source_unknown_kind_rejected() -> None:
    with pytest.raises(ValidationError, match="kind"):
        Source.model_validate({"kind": "bogus", "ref": "x"})


@pytest.mark.parametrize(
    "ref", ["https://code.claude.com/docs/en/hooks#hook-input", "http://example.com/a/b#2-3"]
)
def test_doc_ref_with_section_accepted(ref: str) -> None:
    Source.model_validate({"kind": "doc", "ref": ref, "accessed": "2026-12-17"})


@pytest.mark.parametrize(
    "ref", ["https://code.claude.com/docs/en/hooks", "https://x.com/a#", "hooks#hook-input"]
)
def test_doc_ref_without_section_rejected(ref: str) -> None:
    with pytest.raises(ValidationError, match="not a valid"):
        Source.model_validate({"kind": "doc", "ref": ref, "accessed": "2026-12-17"})


@pytest.mark.parametrize(
    "source",
    [
        {"kind": "doc", "ref": "https://x.com/a#b"},
        {"kind": "commit", "ref": "4b86f14", "accessed": "2026-12-17"},
    ],
)
def test_accessed_only_on_doc(source: dict[str, str]) -> None:
    with pytest.raises(ValidationError, match="accessed is required"):
        Source.model_validate(source)


CONCEPT_GOOD: dict[str, Any] = {
    "title": "Lazy versus greedy regex",
    "kind": "concept",
    "explanation": "`.*?` stops at the first closing tag; `.*` runs to the last one.",
    "why_it_came_up": "Stripping system-reminder blocks from the digest.",
    "category": "Parsing transcripts",
    "part": "fundamentals",
    "rubric": {
        "usage": {"reason": "Only the digest's tag stripping uses it.", "grade": 1},
        "gap_cost": {"reason": "Greedy `.*` would drop the text between two blocks.", "grade": 3},
        "centrality": {"reason": "A detail of regex matching, not a chapter's core.", "grade": 1},
        "level": {"reason": "A non-greedy quantifier is mid-level regex knowledge.", "grade": 1},
    },
    "session_ids": ["abc-123"],
    "sources": [{"kind": "transcript", "ref": "abc-123:L40-48"}],
    "misconception": "Thought `.*` needed a match, so empty blocks would fail.",
    "tags": ["regex"],
    "updates": None,
    "replace_code": False,
}


def test_concept_round_trips() -> None:
    assert Concept.model_validate(CONCEPT_GOOD).model_dump(mode="json") == CONCEPT_GOOD


@pytest.mark.parametrize(
    ("patch", "loc"),
    [
        ({"importance": 2}, ("importance",)),
        (
            {"rubric": {**CONCEPT_GOOD["rubric"], "usage": {"reason": "", "grade": 1}}},
            ("rubric", "usage", "reason"),
        ),
        (
            {"rubric": {**CONCEPT_GOOD["rubric"], "centrality": {"reason": "r", "grade": 4}}},
            ("rubric", "centrality", "grade"),
        ),
        (  # senior is the top level
            {"rubric": {**CONCEPT_GOOD["rubric"], "level": {"reason": "r", "grade": 3}}},
            ("rubric", "level", "grade"),
        ),
        (
            {"rubric": {**CONCEPT_GOOD["rubric"], "gap_cost": {"reason": "r", "grade": True}}},
            ("rubric", "gap_cost", "grade"),
        ),
        ({"kind": "idea"}, ("kind",)),
        ({"category": "  "}, ("category",)),
        ({"part": "misc"}, ("part",)),
        ({"sources": []}, ("sources",)),
        ({"session_ids": []}, ()),  # a transcript source needs its session
        ({"explanation": "x" * 601}, ("explanation",)),
        ({"updates": "../secrets"}, ("updates",)),
        ({"updates": "Lazy-Regex"}, ("updates",)),
    ],
)
def test_concept_rejects(patch: dict[str, Any], loc: tuple[str, ...]) -> None:
    with pytest.raises(ValidationError) as exc:
        Concept.model_validate({**CONCEPT_GOOD, **patch})
    assert [e["loc"] for e in exc.value.errors()] == [loc]


@pytest.mark.parametrize(
    ("grades", "importance"),
    [
        ((3, 3, 3), 18),
        ((2, 2, 3), 10),
        ((1, 3, 0), 3),
        ((3, 0, 3), 0),
    ],
)
def test_rubric_importance_is_exposure_times_severity(
    grades: tuple[int, int, int], importance: int
) -> None:
    usage, gap_cost, centrality = grades
    rubric = {
        "usage": {"reason": "r", "grade": usage},
        "gap_cost": {"reason": "r", "grade": gap_cost},
        "centrality": {"reason": "r", "grade": centrality},
        "level": {"reason": "r", "grade": 2},
    }
    assert (
        Concept.model_validate({**CONCEPT_GOOD, "rubric": rubric}).rubric.importance == importance
    )


@pytest.mark.parametrize(
    ("patch", "signals"),
    [
        (
            {},
            {
                "corrected",
            },
        ),
        ({"misconception": None}, set()),
        ({"session_ids": ["abc-123", "def-456"]}, {"corrected", "recurred"}),
    ],
)
def test_concept_signals(patch: dict[str, Any], signals: set[str]) -> None:
    assert Concept.model_validate({**CONCEPT_GOOD, **patch}).signals == signals


MARKERS = {"markers": {"abc-123": {40, 48}}}


def test_concept_code_only_needs_no_session() -> None:
    code = [{"kind": "code", "ref": "4b86f14:learning_curve/models.py:L12"}]
    concept = Concept.model_validate({**CONCEPT_GOOD, "session_ids": [], "sources": code})
    assert concept.session_ids == []


def test_concept_rejects_ref_from_another_session() -> None:
    payload = {**CONCEPT_GOOD, "sources": [{"kind": "transcript", "ref": "xyz-999:L5"}]}
    with pytest.raises(ValidationError, match="not from a session in session_ids"):
        Concept.model_validate(payload)


@pytest.mark.parametrize("ref", ["abc-123:L41", "abc-123:L40-47"])
def test_concept_rejects_ref_not_at_entry_marker(ref: str) -> None:
    payload = {**CONCEPT_GOOD, "sources": [{"kind": "transcript", "ref": ref}]}
    with pytest.raises(ValidationError, match="is not an entry in the digest"):
        Concept.model_validate(payload, context=MARKERS)


def test_concept_accepts_ref_at_entry_markers() -> None:
    Concept.model_validate(CONCEPT_GOOD, context=MARKERS)


def test_decision_rejects_ref_not_at_entry_marker() -> None:
    with pytest.raises(ValidationError, match="L12 is not an entry in the digest"):
        Decision.model_validate(GOOD, context=MARKERS)


def test_decision_accepts_ref_at_entry_marker() -> None:
    payload = {**GOOD, "source": {"kind": "transcript", "ref": "abc-123:L40"}}
    Decision.model_validate(payload, context=MARKERS)


ANSWER = {
    "notes": ["pydantic-strict-models"],
    "question": "What does extra='forbid' do?",
    "answer": "Unknown keys raise a ValidationError",
    "reason": "Names the error and the trigger.",
    "verdict": "pass",
}


@pytest.mark.parametrize(
    ("patch", "loc"),
    [
        ({"verdict": "maybe"}, ("verdict",)),
        ({"notes": ["Not A Slug"]}, ("notes", 0)),
        ({"notes": []}, ("notes",)),
        ({"answer": "   "}, ("answer",)),
        ({"date": "2026-12-29"}, ("date",)),
    ],
)
def test_answer_rejects(patch: dict[str, Any], loc: tuple[str, ...]) -> None:
    with pytest.raises(ValidationError) as err:
        Answer.model_validate(ANSWER | patch)
    assert err.value.errors()[0]["loc"] == loc


def test_answer_record_needs_full_sha() -> None:
    record = {**ANSWER, "date": "2006-12-29", "commit": "a" * 40}
    assert AnswerRecord.model_validate(record).commit == "a" * 40
    with pytest.raises(ValidationError):
        AnswerRecord.model_validate(record | {"commit": "a64c89f"})
