import json
import os
import re
import subprocess
from pathlib import Path

import pytest

from learning_curve import code
from learning_curve.code import (
    code_context,
    diff_since,
    files,
    history,
    main,
    refs,
    teaching_errors,
    tree,
)
from learning_curve.concept import render_concept
from learning_curve.models import Concept


def commit_file(root: Path, name: str, text: str, message: str = "seed") -> str:
    """Commit `text` as `name` in a fresh repo at `root`; return the commit SHA.

    Ignores global and system git config, so signing, hooks or templates there cannot break it.
    """
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com"]
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    subprocess.run([*git, "init", "-q"], check=True, env=env)
    (root / name).parent.mkdir(parents=True, exist_ok=True)
    (root / name).write_text(text)
    subprocess.run([*git, "add", name], check=True, env=env)
    subprocess.run([*git, "commit", "-qm", message], check=True, env=env)
    out = subprocess.run(
        [*git, "rev-parse", "HEAD"], capture_output=True, text=True, check=True, env=env
    )
    return out.stdout.strip()


def test_code_context_counts_lines_at_commit(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "d/a.py", "1\n2\n3\n")
    line_count = code_context(tmp_path)["line_count"]
    assert line_count(sha, "d/a.py") == 3
    assert line_count(sha, "missing.py") is None
    assert line_count(sha, "d") is None  # a tree, not a blob


def test_files_numbers_lines_under_ref_header(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "d/a.py", "x\ny\n")
    assert files(tmp_path, sha, ["d/a.py"]) == f"{sha}:d/a.py\nL1 x\nL2 y"


def test_files_and_check_agree_on_form_feed(tmp_path: Path) -> None:
    # str.splitlines splits on \x0c, bytes.splitlines does not; both sides use bytes
    sha = commit_file(tmp_path, "a.py", "a\x0cb\n")
    assert files(tmp_path, sha, ["a.py"]).split("\n")[1:] == ["L1 a\x0cb"]
    assert code_context(tmp_path)["line_count"](sha, "a.py") == 1


@pytest.mark.parametrize(
    ("name", "text", "ask", "match"),
    [
        ("a.py", "x\n", "missing.py", "does not exist"),
        ("a.bin", "x\0y\n", "a.bin", "binary"),
    ],
)
def test_files_rejects(tmp_path: Path, name: str, text: str, ask: str, match: str) -> None:
    sha = commit_file(tmp_path, name, text)
    with pytest.raises(ValueError, match=match):
        files(tmp_path, sha, [ask])


def test_files_rejects_past_cap(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sha = commit_file(tmp_path, "a.py", "x\n" * 10)
    monkeypatch.setattr(code, "_MAX_CHARS", 20)
    with pytest.raises(ValueError, match="ask for fewer files"):
        files(tmp_path, sha, ["a.py"])


def test_main_tree_and_short_sha(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    sha = commit_file(tmp_path, "d/a.py", "x\n")
    assert main(["--root", str(tmp_path), "tree"]) == 0
    assert capsys.readouterr().out == "d/a.py\n"
    assert main(["--root", str(tmp_path), "files", "d/a.py"]) == 0
    header = capsys.readouterr().out.splitlines()[0]
    assert sha.startswith(header.removesuffix(":d/a.py"))


def test_tree_prints_non_ascii_path_unquoted(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "café.py", "x\n")
    assert tree(tmp_path, sha) == "café.py\n"


def test_main_rejects_tree_rev(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    commit_file(tmp_path, "d/a.py", "x\n")
    assert main(["--root", str(tmp_path), "--rev", "HEAD:d", "files", "d/a.py"]) == 1
    assert '"--rev"' in capsys.readouterr().out


def test_refs_checks_each_ref_in_prose(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "a.py", "1\n2\n")
    text = f"good `{sha}:a.py:L1-2`, past end `{sha}:a.py:L3`, missing `{sha}:b.py:L1`"
    errors = refs(tmp_path, text)
    assert len(errors) == 2
    assert "only 2 lines" in errors[0]
    assert "does not exist" in errors[1]


def test_main_refs_fails_on_bad_ref(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    sha = commit_file(tmp_path, "a.py", "1\n")
    (tmp_path / "ok.md").write_text(f"`{sha}:a.py:L1`")
    (tmp_path / "bad.md").write_text(f"`{sha}:a.py:L2`")
    assert main(["--root", str(tmp_path), "refs", str(tmp_path / "ok.md")]) == 0
    assert main(["--root", str(tmp_path), "refs", str(tmp_path / "bad.md")]) == 1
    assert "bad.md" in capsys.readouterr().out


def test_refs_rejects_malformed_refs(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "a.py", "1\n")
    text = f"`{sha[:6]}:a.py:L1` `{sha}:a.py:L0` `HEAD:a.py:L1` `{sha}:a.py:L1-`"
    errors = refs(tmp_path, text)
    assert len(errors) == 4
    assert all("is not a valid code ref" in e for e in errors)


@pytest.mark.parametrize(
    "mangled",
    [
        "{sha}earning_curve/a.py",  # `:l` ate `:l`
        "{sha}ade-in.css",  # `:f` ate `:f`, hex run then `-`
        ".ooks/hooks.json",  # `:h` replaced the SHA with `.`
        "vals/x.txt",  # `:e` replaced the SHA with nothing
        "{SHA}v.lock",  # `:u` uppercased the SHA, ate `:u`
        ":a.py",  # $SHA was empty
    ],
)
def test_refs_flags_zsh_mangled_refs(tmp_path: Path, mangled: str) -> None:
    sha = commit_file(tmp_path, "a.py", "1\n")
    errors = refs(tmp_path, f"`{mangled.format(sha=sha, SHA=sha.upper())}:L1`")
    assert len(errors) == 1
    assert "is not a valid code ref" in errors[0]


def test_refs_skips_only_full_transcript_refs(tmp_path: Path) -> None:
    text = "`6a9fdc9c-0206-4024-852f-2d06e022e086:L5-9` `abc:L42`"
    assert refs(tmp_path, text) == ["Value error, ref 'abc:L42' is not a valid code ref"]


def test_refs_checks_paths_with_spaces(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "my dir/a b.py", "1\n")
    text = f"`{sha}:my dir/a b.py:L1` `{sha}:my dir/a b.py:L2` and bare {sha}:my dir/a b.py:L1"
    errors = refs(tmp_path, text)
    # bare: whitespace ends the token, so only `b.py:L1` is a candidate, with no SHA
    assert len(errors) == 2
    assert "only 1 lines" in errors[0]
    assert "'b.py:L1' is not a valid code ref" in errors[1]


def test_refs_reports_missing_git(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", "")
    errors = refs(tmp_path, "`abc1234:a.py:L1`")
    assert len(errors) == 1
    assert "git not found" in errors[0]


def test_refs_reports_non_repo_root(tmp_path: Path) -> None:
    errors = refs(tmp_path, "`abc1234:a.py:L1`")
    assert errors == [f"Value error, {tmp_path} is not a git repository"]


@pytest.mark.parametrize("command", [["tree"], ["files", "a.py"], ["refs", "x.md"]])
def test_main_fails_once_on_non_repo_root(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], command: list[str]
) -> None:
    assert main(["--root", str(tmp_path), *command]) == 1
    out = json.loads(capsys.readouterr().out)
    assert out["errors"] == [
        {"type": "value_error", "loc": ["--root"], "msg": f"{tmp_path} is not a git repository"}
    ]


@pytest.mark.parametrize("command", [["tree"], ["files", "a.py"]])
def test_main_reports_missing_git(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    command: list[str],
) -> None:
    monkeypatch.setenv("PATH", "")
    assert main(["--root", str(tmp_path), *command]) == 1
    assert "git not found" in capsys.readouterr().out


def test_main_refs_ignores_rev(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "a.py", "1\n")
    (tmp_path / "ok.md").write_text(f"`{sha}:a.py:L1`")
    argv = ["--root", str(tmp_path), "--rev", "nope", "refs", str(tmp_path / "ok.md")]
    assert main(argv) == 0


def test_main_refs_reports_missing_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    commit_file(tmp_path, "a.py", "1\n")
    assert main(["--root", str(tmp_path), "refs", str(tmp_path / "gone.md")]) == 1
    assert "No such file" in capsys.readouterr().out


def test_main_refs_reports_non_utf8_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit_file(tmp_path, "a.py", "1\n")
    (tmp_path / "latin1.md").write_bytes(b"caf\xe9")
    assert main(["--root", str(tmp_path), "refs", str(tmp_path / "latin1.md")]) == 1
    assert "can't decode" in capsys.readouterr().out


def section(ref: str, *lines: str) -> str:
    """Return a course section whose In this repo part shows `lines` titled `ref`."""
    return "\n".join(["## In this repo", "", f'```py title="{ref}"', *lines, "```", ""])


@pytest.mark.parametrize(
    ("span", "lines", "ok"),
    [
        ("L1-3", ["def f():", "    x = 1", "    return x"], True),
        ("L2-3", ["x = 1", "return x"], True),  # dedented
        (
            "L1-4",
            [
                "def f():",
                "    ...",
                "",
            ],
            True,
        ),
        ("L1-3", ["def f():", "    # ...", "    return x"], True),
        ("L1-3", ["def f():", "    # ..."], True),
        ("L1", ["def f():"], True),
        ("L1-3", ["def f():", "    return x"], False),  # a line left out with no marker
        ("L1-3", ["def f():", "    x = 1"], False),  # stops short
        ("L1-3", ["def f():", "    x = 2", "    return x"], False),
        ("L1-3", ["def f():", "    ...", "    x = 2"], False),
        ("L1", ["def f():", "    x = 1"], False),  # past the cited range
    ],
)
def test_shown_code_matches_its_cited_lines(
    tmp_path: Path, span: str, lines: list[str], ok: bool
) -> None:
    sha = commit_file(tmp_path, "a.py", "def f():\n    x = 1\n    return x\n\n")
    errors = teaching_errors(tmp_path, section(f"{sha}:a.py:{span}", *lines))
    assert (errors == []) is ok


def test_repo_part_must_show_code(tmp_path: Path) -> None:
    untitled = "```py\nx\n```\n"
    assert "shows no code" in teaching_errors(tmp_path, f"## In this repo\n\n{untitled}")[0]
    assert teaching_errors(tmp_path, f"## The concept\n\n{untitled}") == []


def test_note_links_must_be_on_the_line_quiz_reads(tmp_path: Path) -> None:
    link = "[a](../../concepts/a.md)"
    assert teaching_errors(tmp_path, f"Notes: {link}\n") == []
    assert "`Notes:`" in teaching_errors(tmp_path, f"Notes this leads into:\n- {link}\n")[0]


def test_main_refs_fails_on_a_section_without_code(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit_file(tmp_path, "a.py", "1\n")
    (tmp_path / "s.md").write_text("## In this repo\n\nprose\n")
    assert main(["--root", str(tmp_path), "refs", str(tmp_path / "s.md")]) == 1
    assert "shows no code" in capsys.readouterr().out


def test_diff_since_shows_only_the_cited_file(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "app/[id].py", "old\n")
    commit_file(tmp_path, "app/i.py", "other\n")  # `[id]` as a glob would match this
    assert diff_since(tmp_path, sha, "app/[id].py") == ""
    commit_file(tmp_path, "app/[id].py", "new\n")
    diff = diff_since(tmp_path, sha, "app/[id].py")
    assert "-old\n+new\n" in diff
    assert "other" not in diff


def test_diff_since_follows_a_rename(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "old.py", "1\n2\n3\n4\n")
    (tmp_path / "old.py").rename(tmp_path / "new.py")
    subprocess.run(["git", "-C", str(tmp_path), "rm", "-q", "--cached", "old.py"], check=True)
    commit_file(tmp_path, "new.py", "1\n2\n3\nfour\n")
    diff = diff_since(tmp_path, sha, "old.py")
    assert "rename from old.py\nrename to new.py" in diff
    assert "-4\n+four\n" in diff
    assert "-1\n" not in diff


def test_history_prints_bodies_of_commits_touching_paths_newest_first(tmp_path: Path) -> None:
    commit_file(tmp_path, "a/x.py", "1\n", "first a\n\nwhy a")
    commit_file(tmp_path, "b/y.py", "1\n", "only b")
    sha = commit_file(tmp_path, "a/x.py", "2\n", "second a")
    text = history(tmp_path, sha, ["a"])
    headers = re.findall(r"^[0-9a-f]{7,} \d{4}-\d{2}-\d{2} (.*)$", text, re.MULTILINE)
    assert headers == ["second a", "first a"]
    assert "\nwhy a\n" in text
    assert "only b" not in text


def test_history_pages_at_commit_boundaries(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sha = commit_file(tmp_path, "a.py", "1\n", "one")
    with pytest.raises(ValueError, match="no commit up to"):
        history(tmp_path, sha, ["nope"])
    commit_file(tmp_path, "a.py", "2\n", "two")
    sha = commit_file(tmp_path, "a.py", "3\n", "three")
    monkeypatch.setattr(code, "_MAX_CHARS", 5)
    page = history(tmp_path, sha, ["a.py"], 2)
    assert page.startswith("page 2 of 3\n\n")
    assert page.endswith(" two\n")
    with pytest.raises(ValueError, match="past the last page, 3"):
        history(tmp_path, sha, ["a.py"], 4)


def test_main_history_reads_up_to_rev(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    first = commit_file(tmp_path, "a.py", "1\n", "old")
    commit_file(tmp_path, "a.py", "2\n", "new")
    assert main(["--root", str(tmp_path), "--rev", first, "history", "a.py", "--page", "1"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("page 1 of 1\n\n")
    assert out.endswith(" old\n")


def write_note(path: Path, *refs: str) -> str:
    """Write a note at `path` citing `refs` as code sources; return the path as a CLI argument."""
    grade = {"reason": "r", "grade": 1}
    concept = Concept.model_validate(
        {
            "title": "t",
            "kind": "concept",
            "explanation": "e",
            "why_it_came_up": "w",
            "category": "c",
            "part": "project",
            "rubric": dict.fromkeys(["usage", "gap_cost", "centrality", "level"], grade),
            "sources": [{"kind": "code", "ref": ref} for ref in refs],
        }
    )
    path.write_text(render_concept(concept))
    return str(path)


def test_main_drift_lists_only_notes_whose_code_changed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit_file(tmp_path, "same.py", "1\n")
    sha = commit_file(tmp_path, "a.py", "old\n2\n")
    stale = write_note(tmp_path / "stale.md", f"{sha}:a.py:L1", f"{sha}:a.py:L2")
    fresh = write_note(tmp_path / "fresh.md", f"{sha}:same.py:L1")
    commit_file(tmp_path, "a.py", "new\n2\n")
    assert main(["--root", str(tmp_path), "drift", stale, fresh]) == 0
    out = capsys.readouterr().out
    assert out.startswith(f"# {stale}\n{sha}:a.py:L1\n{sha}:a.py:L2\ndiff --git")
    assert out.count("-old\n+new\n") == 1  # two refs to one file, one diff
    assert "fresh.md" not in out


def test_main_drift_reports_every_bad_note(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit_file(tmp_path, "a.py", "1\n")
    lost = write_note(tmp_path / "lost.md", "abc1234:a.py:L1")  # no such commit
    assert main(["--root", str(tmp_path), "drift", lost, str(tmp_path / "gone.md")]) == 1
    errors = json.loads(capsys.readouterr().out)["errors"]
    assert [e["type"] for e in errors] == ["value_error"] * 2
    assert "does not exist at abc1234" in errors[0]["msg"]
    assert "No such file" in errors[1]["msg"]
