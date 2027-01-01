import io
import json
from pathlib import Path

import pytest

from learning_curve.course import init, pick
from learning_curve.quiz import main, queue
from tests.test_code import commit_file
from tests.test_course import make_course

ANSWER = {
    "notes": ["pydantic-strict-models"],
    "question": "What does extra='forbid' do?",
    "answer": "Unknown keys raise a ValidationError.",
    "reason": "Names the error and the trigger.",
    "verdict": "pass",
}


def test_record_appends_stamped_line(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "a.txt", "x\n")
    init(tmp_path)
    payload = tmp_path / "answer.json"
    payload.write_text(json.dumps(ANSWER))
    for _ in range(2):
        assert main(["--root", str(tmp_path), "record", str(payload)]) == 0
    lines = (tmp_path / ".lc-course" / "quiz.jsonl").read_text().splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0]) == {**ANSWER, "date": json.loads(lines[0])["date"], "commit": sha}


def test_record_reads_stdin(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    commit_file(tmp_path, "a.txt", "x\n")
    init(tmp_path)
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(ANSWER)))
    assert main(["--root", str(tmp_path), "record"]) == 0
    line = (tmp_path / ".lc-course" / "quiz.jsonl").read_text()
    assert json.loads(line)["notes"] == ANSWER["notes"]


def test_record_outside_git_faills(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    init(tmp_path)
    payload = tmp_path / "answer.json"
    payload.write_text(json.dumps(ANSWER))
    assert main(["--root", str(tmp_path), "record", str(payload)]) == 1
    assert json.loads(capsys.readouterr().out)["errors"][0]["type"] == "git_error"


def test_status_latest_verdict_wins_and_skips_torn_lines(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit_file(tmp_path, "a.txt", "x\n")
    init(tmp_path)
    payload = tmp_path / "answer.json"
    for verdict in ("fail", "pass"):
        payload.write_text(json.dumps({**ANSWER, "verdict": verdict}))
        main(["--root", str(tmp_path), "record", str(payload)])
    with (tmp_path / ".lc-course" / "quiz.jsonl").open("a") as f:
        f.write('{"notes": ["torn}')  # a crash mid-append
    capsys.readouterr()
    assert main(["--root", str(tmp_path), "status"]) == 0
    assert capsys.readouterr().out == "pass    pydantic-strict-models\n"


def test_status_without_log_prints_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--root", str(tmp_path), "status"]) == 0
    assert capsys.readouterr().out == ""


def write_note(root: Path, slug: str, usage: int, gap_cost: int) -> None:
    """Write a note with just the front matter `read_front` parses; centrality is 1."""
    grades = {"usage": usage, "gap_cost": gap_cost, "centrality": 1, "level": 1}
    rubric = {key: {"reason": "r", "grade": g} for key, g in grades.items()}
    front = {"session_ids": [], "sources": [], "category": "c", "part": "project", "rubric": rubric}
    lines = "".join(f"{key}: {json.dumps(value)}\n" for key, value in front.items())
    path = root / ".lc-course" / "docs" / "concepts" / f"{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\n{lines}---\n# {slug}\n", encoding="utf-8")


def test_queue_keeps_unpassed_used_notes_of_checked_sections_by_importance(
    tmp_path: Path,
) -> None:
    init(tmp_path, "mid")
    make_course(tmp_path, ["a/one", "a/two", "a/off"])
    links = {
        "one": ["tie-1", "low", "passed"],
        "two": ["tie-2", "top", "tie-1", "unused", "half"],
        "off": ["skipped"],
    }
    for section, slugs in links.items():
        notes = ", ".join(f"[{s}](../../concepts/{s}.md)" for s in slugs)
        (tmp_path / ".lc-course" / "docs" / "course" / "a" / f"{section}.md").write_text(
            f"# s\n\nNotes: {notes}\n"
        )
    # importance = (usage + 1) * gap_cost
    for slug, usage, gap_cost in [
        ("tie-1", 1, 2),
        ("tie-2", 1, 2),
        ("low", 1, 1),
        ("top", 2, 3),
        ("passed", 3, 3),
        ("unused", 0, 3),
        ("half", 1, 1),
        ("skipped", 3, 3),
    ]:
        write_note(tmp_path, slug, usage, gap_cost)
    pick(tmp_path, ["a/off"], checked=False)
    log = [
        {**ANSWER, "notes": [n], "verdict": v, "date": "2026-12-30", "commit": "0" * 40}
        for n, v in [("passed", "pass"), ("half", "partial")]
    ]
    (tmp_path / ".lc-course" / "quiz.jsonl").write_text("".join(json.dumps(e) + "\n" for e in log))
    assert queue(tmp_path) == [("a/two", ["top", "tie-2", "half"]), ("a/one", ["tie-1", "low"])]


def test_next_prints_queue_and_fails_on_bad_config(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    init(tmp_path, "mid")
    make_course(tmp_path, ["a/one"])
    (tmp_path / ".lc-course" / "docs" / "course" / "a" / "one.md").write_text(
        "# s\n\nNotes: [x](../../concepts/x.md)\n"
    )
    write_note(tmp_path, "x", 1, 1)
    assert main(["--root", str(tmp_path), "next"]) == 0
    assert capsys.readouterr().out == "a/one: x\n"
    (tmp_path / ".lc-course" / "config.json").write_text("{}")  # no level
    assert main(["--root", str(tmp_path), "next"]) == 1
    assert json.loads(capsys.readouterr().out)["errors"][0]["type"] == "value_error"


def test_status_applies_one_verdict_to_every_listed_note(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit_file(tmp_path, "a.txt", "x\n")
    init(tmp_path)
    payload = tmp_path / "answer.json"
    payload.write_text(json.dumps({**ANSWER, "notes": ["a-note", "b-note"], "verdict": "partial"}))
    main(["--root", str(tmp_path), "record", str(payload)])
    capsys.readouterr()
    assert main(["--root", str(tmp_path), "status"]) == 0
    assert capsys.readouterr().out == "partial a-note\npartial b-note\n"
