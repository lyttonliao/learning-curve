import json
from pathlib import Path

import pytest

from learning_curve.course import init
from learning_curve.quiz import main
from tests.test_code import commit_file

ANSWER = {
    "note": "pydantic-strict-models",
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
    lines = (tmp_path / ".course" / "quiz.jsonl").read_text().splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0]) == {**ANSWER, "date": json.loads(lines[0])["date"], "commit": sha}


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
    with (tmp_path / ".course" / "quiz.jsonl").open("a") as f:
        f.write('{"note": "torn}')  # a crash mid-append
    capsys.readouterr()
    assert main(["--root", str(tmp_path), "status"]) == 0
    assert capsys.readouterr().out == "pass    pydantic-strict-models\n"


def test_status_without_log_prints_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--root", str(tmp_path), "status"]) == 0
    assert capsys.readouterr().out == ""
