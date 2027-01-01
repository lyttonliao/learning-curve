import io
import json
import re
from pathlib import Path

import pytest

from learning_curve.course import (
    decision_index,
    done,
    init,
    main,
    outline,
    pending,
    pick,
    sections,
    session_end,
    site_config,
)


def make_session(
    root: Path, session_id: str = "s1", text: str = '{"timestamp": "2026-11-18T09:00:00.000Z"}\n'
) -> dict[str, str]:
    """Write a fake transcript outside `root` and return the matching hook payload."""
    transcript = root.parent / f"{root.name}-src.jsonl"
    transcript.write_text(text, encoding="utf-8")
    return {"session_id": session_id, "transcript_path": str(transcript), "cwd": str(root)}


def queue_lines(root: Path) -> list[dict[str, str]]:
    text = (root / ".lc-course" / "staged" / "queue.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def test_init_creates_dirs_and_gitignore_and_is_rerunnable(tmp_path: Path) -> None:
    init(tmp_path)
    init(tmp_path)
    assert (tmp_path / ".lc-course" / "transcripts").is_dir()
    assert (tmp_path / ".lc-course" / "staged").is_dir()
    assert (tmp_path / ".lc-course" / ".gitignore").read_text() == "*\n"


def test_session_end_copies_transcript_and_queues(tmp_path: Path) -> None:
    init(tmp_path)
    session_end(make_session(tmp_path, "s1", "line\n"))
    copy = tmp_path / ".lc-course" / "transcripts" / "s1.jsonl"
    assert copy.read_text() == "line\n"
    [entry] = queue_lines(tmp_path)
    assert entry["session_id"] == "s1"
    assert entry["ended_at"]


def test_resumed_session_recopies_but_keeps_one_queue_entry(tmp_path: Path) -> None:
    init(tmp_path)
    session_end(make_session(tmp_path, "s1", "short\n"))
    session_end(make_session(tmp_path, "s1", "short\nlonger\n"))
    copy = tmp_path / ".lc-course" / "transcripts" / "s1.jsonl"
    assert copy.read_text() == "short\nlonger\n"
    assert len(queue_lines(tmp_path)) == 1


def test_opted_out_project_is_untouched(tmp_path: Path) -> None:
    session_end(make_session(tmp_path))
    assert not (tmp_path / ".lc-course").exists()


@pytest.mark.parametrize("session_id", ["../evil", "a/b", "", "a b"])
def test_bad_session_id_is_rejected_before_any_write(tmp_path: Path, session_id: str) -> None:
    init(tmp_path)
    payload = make_session(tmp_path, session_id)
    with pytest.raises(ValueError, match="bad session_id"):
        session_end(payload)
    assert list((tmp_path / ".lc-course" / "transcripts").iterdir()) == []


def test_pending_lists_in_order_and_is_empty_without_a_queue(tmp_path: Path) -> None:
    init(tmp_path)
    assert pending(tmp_path) == []
    for sid in ("b", "a", "c"):
        session_end(make_session(tmp_path, sid))
    assert pending(tmp_path) == ["b", "a", "c"]


def test_pending_orders_by_session_start_not_queue_order(tmp_path: Path) -> None:
    init(tmp_path)
    for sid, stamp in (("late", "2026-11-20T10:00:00.000Z"), ("early", "2026-11-18T09:00:00.000Z")):
        session_end(
            make_session(tmp_path, sid, f'{{"type": "mode"}}\n{{"timestamp": "{stamp}"}}\n')
        )
    assert pending(tmp_path) == ["early", "late"]


@pytest.mark.parametrize(
    ("text", "match"),
    [('{"type": "mode"}\n', "no timestamp"), ('{"timestamp": "yesterday"}\n', "yesterday")],
)
def test_pending_fails_on_an_unreadable_start_time(tmp_path: Path, text: str, match: str) -> None:
    init(tmp_path)
    session_end(make_session(tmp_path, "s1", text))
    with pytest.raises(ValueError, match=match):
        pending(tmp_path)


def test_pending_lists_a_session_queued_twice_once(tmp_path: Path) -> None:
    init(tmp_path)
    session_end(make_session(tmp_path, "s1"))
    queue = tmp_path / ".lc-course" / "staged" / "queue.jsonl"
    queue.write_text(queue.read_text() * 2, encoding="utf-8")  # two hooks raced past the check
    assert pending(tmp_path) == ["s1"]


def test_pending_fails_on_a_missing_transcript(tmp_path: Path) -> None:
    init(tmp_path)
    session_end(make_session(tmp_path, "s1"))
    (tmp_path / ".lc-course" / "transcripts" / "s1.jsonl").unlink()
    with pytest.raises(FileNotFoundError):
        pending(tmp_path)


def test_done_removes_only_the_given_ids(tmp_path: Path) -> None:
    init(tmp_path)
    for sid in ("a", "b", "c"):
        session_end(make_session(tmp_path, sid))
    done(tmp_path, ["a", "c", "unknown"])
    assert pending(tmp_path) == ["b"]


def test_done_on_a_missing_queue_does_not_crash(tmp_path: Path) -> None:
    init(tmp_path)
    done(tmp_path, ["a"])
    assert pending(tmp_path) == []


def test_done_without_init_does_not_crash(tmp_path: Path) -> None:
    done(tmp_path, ["a"])
    assert not (tmp_path / ".lc-course").exists()


def test_corrupt_queue_line_is_skipped(tmp_path: Path) -> None:
    init(tmp_path)
    session_end(make_session(tmp_path, "a"))
    queue = tmp_path / ".lc-course" / "staged" / "queue.jsonl"
    with queue.open("a", encoding="utf-8") as f:
        f.write('{"session_id": "b", "ended')  # half-written append
    session_end(make_session(tmp_path, "c"))
    assert pending(tmp_path) == ["a", "c"]


def test_main_session_end_reads_stdin_and_queues(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    init(tmp_path)
    payload = make_session(tmp_path, "s1")
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
    main(["session-end"])
    assert pending(tmp_path) == ["s1"]


def test_main_session_end_fails_open_on_missing_transcript(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    init(tmp_path)
    payload = {"session_id": "s1", "transcript_path": str(tmp_path / "nope"), "cwd": str(tmp_path)}
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
    main(["session-end"])  # must not raise
    err = capsys.readouterr().err
    # ISO timestamp, then the exception type, so the log line is self-explanatory.
    assert re.match(r"\d{4}-\d\d-\d\dT.* session-end failed: FileNotFoundError:", err)
    assert pending(tmp_path) == []


def test_main_session_end_fails_open_on_garbage_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO("not json"))
    main(["session-end"])
    assert "session-end failed" in capsys.readouterr().err


def test_main_init_queue_done_round_trip(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["--root", str(tmp_path), "init"])
    session_end(make_session(tmp_path, "s1"))
    main(["--root", str(tmp_path), "queue"])
    assert capsys.readouterr().out == "s1\n"
    main(["--root", str(tmp_path), "done", "s1"])
    assert pending(tmp_path) == []


def test_init_writes_level_only_when_given(tmp_path: Path) -> None:
    init(tmp_path, "senior")
    init(tmp_path)  # re-run without --level keeps it
    config = json.loads((tmp_path / ".lc-course" / "config.json").read_text(encoding="utf-8"))
    assert config == {"level": 2}


def make_course(root: Path, lines: list[str], files: list[str] | None = None) -> None:
    """Write `sections.txt` (a bare id is level mid) and a file per id in `files` (default: all)."""
    course = root / ".lc-course" / "docs" / "course"
    for section_id in files if files is not None else [line.split()[0] for line in lines]:
        (course / f"{section_id}.md").parent.mkdir(parents=True, exist_ok=True)
        (course / f"{section_id}.md").write_text("# s\n", encoding="utf-8")
    text = "".join(f"{line if ' ' in line else line + ' mid'}\n" for line in lines)
    (course / "sections.txt").write_text(text, encoding="utf-8")


def test_outline_follows_sections_txt_order(tmp_path: Path) -> None:
    init(tmp_path, "mid")
    make_course(tmp_path, ["b/two", "a/one"])  # file order, not name order
    (tmp_path / ".lc-course" / "docs" / "course" / "b" / "chapter.md").write_text(
        "# b\n", encoding="utf-8"
    )
    assert outline(tmp_path) == [("b", "two", True), ("a", "one", True)]


def test_outline_unchecks_sections_below_level(tmp_path: Path) -> None:
    init(tmp_path, "mid")
    make_course(tmp_path, ["a/basic beginner", "a/core mid", "a/top senior"])
    assert outline(tmp_path) == [("a", "basic", False), ("a", "core", True), ("a", "top", True)]


def test_outline_applies_explicit_picks_over_level_default(tmp_path: Path) -> None:
    init(tmp_path, "senior")
    make_course(tmp_path, ["a/basic beginner", "a/top senior"])
    picks = {"checked": ["a/basic"], "unchecked": ["a/top"]}
    (tmp_path / ".lc-course" / "selection.json").write_text(json.dumps(picks), encoding="utf-8")
    assert outline(tmp_path) == [("a", "basic", True), ("a", "top", False)]


def test_sections_reports_every_problem_at_once(tmp_path: Path) -> None:
    lines = ["a/one", "a/one", "a/ghost", "a/bad wizard"]
    make_course(tmp_path, lines, files=["a/one", "a/extra"])
    with pytest.raises(ValueError) as e:
        sections(tmp_path)
    assert str(e.value).endswith(
        "line 4 is not `<chapter>/<section> <beginner|mid|senior>`; a/one listed twice; "
        "a/bad has no file; a/ghost has no file; a/extra is not listed"
    )


def test_outline_without_config_hints_at_init(tmp_path: Path) -> None:
    init(tmp_path)
    with pytest.raises(FileNotFoundError, match="init --level"):
        outline(tmp_path)


@pytest.mark.parametrize(
    "text",
    ["{", "{}", "[]", '{"level": "senior"}', '{"level": 3}', '{"level": true}', '{"level": 1.0}'],
)
def test_outline_rejects_malformed_config(tmp_path: Path, text: str) -> None:
    init(tmp_path)
    (tmp_path / ".lc-course" / "config.json").write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match="init --level"):
        outline(tmp_path)


@pytest.mark.parametrize("text", ["{", "[]", '{"checked": "a"}', '{"unchecked": [1]}'])
def test_outline_rejects_malformed_selection(tmp_path: Path, text: str) -> None:
    init(tmp_path, "mid")
    make_course(tmp_path, ["a/one"])
    (tmp_path / ".lc-course" / "selection.json").write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match="selection.json is malformed"):
        outline(tmp_path)


def test_pick_moves_an_id_between_lists(tmp_path: Path) -> None:
    init(tmp_path, "mid")
    make_course(tmp_path, ["a/one"])
    pick(tmp_path, ["a/one"], checked=True)
    pick(tmp_path, ["a/one"], checked=False)
    data = json.loads((tmp_path / ".lc-course" / "selection.json").read_text(encoding="utf-8"))
    assert data == {"checked": [], "unchecked": ["a/one"]}


def test_pick_rejects_unknown_id_and_saves_nothing(tmp_path: Path) -> None:
    init(tmp_path)
    make_course(tmp_path, ["a/one"])
    with pytest.raises(ValueError, match="no section named a/typo"):
        pick(tmp_path, ["a/one", "a/typo"], checked=False)
    assert not (tmp_path / ".lc-course" / "selection.json").exists()


def test_main_reports_failures_as_json(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    init(tmp_path, "mid")
    assert main(["--root", str(tmp_path), "list"]) == 1  # no sections.txt
    assert '"type": "io_error"' in capsys.readouterr().out
    make_course(tmp_path, ["a/one"])
    assert main(["--root", str(tmp_path), "check", "typo"]) == 1
    assert "no section named typo" in capsys.readouterr().out
    assert main(["--root", str(tmp_path), "list"]) == 0
    assert capsys.readouterr().out == "a\n  [x] a/one\n"


def test_site_config_keeps_checked_sections_in_order_and_drops_empty_chapters(
    tmp_path: Path,
) -> None:
    init(tmp_path, "mid")
    make_course(tmp_path, ["b/two", "b/low beginner", "a/one beginner"])
    course = tmp_path / ".lc-course" / "docs" / "course"
    (course / "b" / "chapter.md").write_text("# B: the model\n", encoding="utf-8")
    nav = site_config(tmp_path).split("nav:\n")[1]
    assert nav == ('  - "B: the model":\n    - course/b/chapter.md\n    - course/b/two.md\n')


def test_site_config_links_the_decision_table_last_and_only_when_adrs_exist(
    tmp_path: Path,
) -> None:
    init(tmp_path, "mid")
    make_course(tmp_path, ["a/one beginner"])  # unchecked, so no chapter.md is read
    assert "decisions/index.md" not in site_config(tmp_path)
    decisions = tmp_path / ".lc-course" / "docs" / "decisions"
    decisions.mkdir(parents=True)
    (decisions / "0001-a.md").write_text("# 0001. A\n", encoding="utf-8")
    assert site_config(tmp_path).endswith("nav:\n  - decisions/index.md\n")


def test_site_writes_everything_inside_lc_course_and_names_the_site_after_the_folder(
    tmp_path: Path,
) -> None:
    root = tmp_path / "my-app"
    init(root, "mid")
    make_course(root, ["a/one beginner"])
    assert main(["--root", str(root), "site"]) == 0
    assert 'site_name: "my-app"\n' in (root / ".lc-course" / "mkdocs.yml").read_text()
    assert (root / ".lc-course" / "docs" / "stylesheets" / "theme.css").is_file()
    assert sorted(p.name for p in root.iterdir()) == [".lc-course"]
    assert not (root / ".lc-course" / "docs" / "index.html").exists()  # empty nav
    decisions = root / ".lc-course" / "docs" / "decisions"
    decisions.mkdir()
    (decisions / "0001-a.md").write_text("# 0001. A\n", encoding="utf-8")
    assert main(["--root", str(root), "site"]) == 0
    redirect = (root / ".lc-course" / "docs" / "index.html").read_text()
    assert 'url=decisions/"' in redirect


def test_site_root_redirects_to_the_first_page_in_the_nav(tmp_path: Path) -> None:
    init(tmp_path, "mid")
    make_course(tmp_path, ["b/two"])
    (tmp_path / ".lc-course" / "docs" / "course" / "b" / "chapter.md").write_text("# B\n")
    assert main(["--root", str(tmp_path), "site"]) == 0
    redirect = (tmp_path / ".lc-course" / "docs" / "index.html").read_text()
    assert 'url=course/b/chapter/"' in redirect


def test_decision_index_is_one_row_per_adr_in_number_order(tmp_path: Path) -> None:
    decisions = tmp_path / ".lc-course" / "docs" / "decisions"
    decisions.mkdir(parents=True)
    (decisions / "0010-b.md").write_text(
        '---\ndate: 2026-12-02\nstatus: "superseded-by-0011"\n---\n\n# 0010. Pick a | b\n',
        encoding="utf-8",
    )
    (decisions / "0002-a.md").write_text(
        '---\ndate: 2026-12-01\nstatus: "accepted"\n---\n\n# 0002. Use A\n', encoding="utf-8"
    )
    (decisions / "notes.md").write_text("# not an ADR\n", encoding="utf-8")
    rows = decision_index(tmp_path).splitlines()[-2:]
    assert rows == [
        "| 0002 | [Use A](0002-a.md) | accepted | 2026-12-01 |",
        "| 0010 | [Pick a \\| b](0010-b.md) | superseded by 0011 | 2026-12-02 |",
    ]
