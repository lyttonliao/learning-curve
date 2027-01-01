"""Digest of a repo at one commit: the file tree, then line-numbered files the model picks."""

import argparse
import re
import subprocess
import sys
from collections.abc import Sequence
from functools import cache
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from learning_curve.concept import read_front
from learning_curve.errors import fail
from learning_curve.models import Source


def blob_lines(root: Path, sha: str, path: str) -> list[bytes] | None:
    """Return the lines of `path` at commit `sha` in `root`, or None if no such file.

    The single source of line numbers for both the digest and the code-ref check.
    """
    # cat-file blob, not show: show prints a directory listing for a tree and exits 0
    blob = subprocess.run(
        ["git", "-C", str(root), "cat-file", "blob", f"{sha}:{path}"],
        capture_output=True,
        check=False,
    )
    return blob.stdout.splitlines() if blob.returncode == 0 else None


def diff_since(root: Path, sha: str, path: str) -> str:
    """Return the diff of `path` from commit `sha` to HEAD, empty if it did not change.

    Follows a rename, so a moved file does not read as a deleted one.
    """

    def diff(*args: str) -> str:
        out = subprocess.run(
            ["git", "-C", str(root), "diff", "--no-ext-diff", "--no-color", "--find-renames"]
            + [*args],
            capture_output=True,
            check=True,
        )
        return out.stdout.decode(errors="replace")

    # git pairs a rename only when it sees both paths, so look for the new one in the whole tree
    renames = diff("--name-status", "--diff-filter=R", "-z", sha, "HEAD").split("\0")
    moved = dict(zip(renames[1::3], renames[2::3], strict=False))  # status, old, new, repeated
    paths = [path, moved[path]] if path in moved else [path]
    # top: refs are relative to the repo root; literal: `[id].tsx` is a name, not a glob
    return diff(sha, "HEAD", "--", *(f":(top,literal){p}" for p in paths))


def repo_error(root: Path) -> str | None:
    """Return why code refs cannot be checked in `root` (no git, not a repo), or None."""
    try:
        check = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--git-dir"], capture_output=True, check=False
        )
    except FileNotFoundError:
        return "git not found; code refs are checked against git history"
    return None if check.returncode == 0 else f"{root} is not a git repository"


def code_context(root: Path) -> dict[str, Any]:
    """Build the validation context that checks code refs against `root`'s git history.

    Checks the repo on the first code ref, not up front, so a payload with none needs no git.
    """
    repo = cache(lambda: repo_error(root))

    def line_count(sha: str, path: str) -> int | None:
        if error := repo():
            raise ValueError(error)  # ValueError, so Pydantic reports it as a JSON error
        lines = blob_lines(root, sha, path)
        return None if lines is None else len(lines)

    return {"line_count": line_count}


_MAX_CHARS = 100_000  # one model read; past it the model asks for fewer files


def tree(root: Path, sha: str) -> str:
    """Return every path tracked at commit `sha`, one per line."""
    return subprocess.run(
        ["git", "-C", str(root), "ls-tree", "-r", "--name-only", "-z", sha],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.replace("\0", "\n")  # -z: real names, not "caf\303\251.py"


def files(root: Path, sha: str, paths: Sequence[str]) -> str:
    """Return each file at `sha` under a `<sha>:<path>` header, its lines as `L<n> <text>`.

    Header plus line number is the code ref, so every line is citable.

    Raises:
        ValueError: a path with no file or a binary file at `sha` or output past `_MAX_CHARS`.
    """
    out = []
    for path in paths:
        lines = blob_lines(root, sha, path)
        if lines is None:
            raise ValueError(f"{path} does not exist at {sha}")
        if any(b"\0" in line for line in lines):  # git's own binary heuristic
            raise ValueError(f"{path} is binary at {sha}")
        numbered = (f"L{n} {line.decode(errors='replace')}" for n, line in enumerate(lines, 1))
        out.append("\n".join([f"{sha}:{path}", *numbered]))
    text = "\n\n".join(out)
    if len(text) > _MAX_CHARS:
        raise ValueError(f"{len(text):,} chars is over {_MAX_CHARS:,}; ask for fewer files")
    return text


def history(root: Path, sha: str, paths: Sequence[str], page: int = 1) -> str:
    """Return page `page` of the messages of every commit up to `sha` that touched `paths`.

    Newest first; each commit is `<sha> <date> <subject>`, then its body: the reasons live in
    bodies. Pages split at commit boundaries under `_MAX_CHARS`, so no commit is cut or dropped.

    Raises:
        ValueError: no commit touches `paths`, or `page` is past the last page.
    """
    log = subprocess.run(
        ["git", "-C", str(root), "log", "-z", "--format=%h %as %s%n%b", sha, "--"]
        + [f":(top,literal){p}" for p in paths],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    commits = [commit for commit in log.split("\0") if commit]
    if not commits:
        raise ValueError(f"no commit up to {sha} touches {', '.join(paths)}")
    pages: list[list[str]] = [[]]
    size = 0
    for commit in commits:
        # a single commit past the cap gets a page to itself rather than being cut
        if pages[-1] and size + len(commit) > _MAX_CHARS:
            pages.append([])
            size = 0
        pages[-1].append(commit)
        size += len(commit) + 1
    if not 1 <= page <= len(pages):
        raise ValueError(f"page {page} is past the last page, {len(pages)}")
    return f"page {page} of {len(pages)}\n\n" + "\n".join(pages[page - 1])


# Every token ending in `:L<n>` is a candidate, except a full transcript ref (UUID session id),
# so Source rejects any malformed code ref loudly. Guessing what a malformed ref looks like
# failed: zsh `$SHA:<path>` can eat the `:`, uppercase the SHA (`:u`) or replace it (`:h`, `:e`).
# A whole backtick span may hold a path with spaces; outside backticks, whitespace ends a token.
_REF_CANDIDATE = re.compile(r"`([^`\n]*:L\d+(?:-\d*)?)`|([^\s`()\[\]\"']*:L\d+(?:-\d*)?)")
_TRANSCRIPT_REF = re.compile(
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}:L\d+(?:-\d+)?"
)


def refs(root: Path, text: str) -> list[str]:
    """Return one error message per code ref in `text` that fails the `Source` check."""
    context = code_context(root)
    errors = []
    for match in _REF_CANDIDATE.finditer(text):
        ref = match[1] or match[2]
        if _TRANSCRIPT_REF.fullmatch(ref):
            continue
        try:
            Source.model_validate({"kind": "code", "ref": ref}, context=context)
        except ValidationError as e:
            errors.append(e.errors()[0]["msg"])
    return errors


_REPO_PART = re.compile(r"^## In this repo$", re.MULTILINE)
_SHOWN_CODE = re.compile(
    r'^```[^\s`]+ title="([^"\n]+):L(\d+)(?:-(\d+))?"\n(.*?)^```$', re.M | re.S
)
_SKIPPED = {"...", "// ...", "# ...", "-- ...", "{/* ... */}"}


def _shows(shown: Sequence[str], cited: Sequence[str]) -> bool:
    """Return whether `shown` is `cited` in order, a `...` line standing for any lines left out."""
    rest = iter(cited)
    skipping = False
    for line in shown:
        if line in _SKIPPED:
            skipping = True
        elif line not in rest if skipping else line != next(rest, None):
            return False
        else:
            skipping = False
    return skipping or next(rest, None) is None


def teaching_errors(root: Path, text: str) -> list[str]:
    """Return why a course section fails to show the code it teaches, one message per fault.

    A section with an In this repo part shows at least one block there titled with its code ref,
    every titled block matches the lines it cites (indentation aside), and linked notes sit on a
    `Notes:` line, the only one `/quiz` reads. Other Markdown passes.
    """
    errors = []
    parts = _REPO_PART.split(text, maxsplit=1)
    if len(parts) == 2 and not _SHOWN_CODE.search(parts[1]):
        errors.append('In this repo shows no code: add a ```<lang> title="<sha>:<path>:L<n>" block')
    for block in _SHOWN_CODE.finditer(text):
        source, first, last = block[1], int(block[2]), int(block[3] or block[2])
        lines = blob_lines(root, *source.split(":", 1)) if ":" in source else None
        if lines is None:
            continue  # `refs` reports a ref that does not resolve
        cited = [line.decode(errors="replace").strip() for line in lines[first - 1 : last]]
        if not _shows([line.strip() for line in block[4].splitlines()], cited):
            errors.append(
                f"the block titled {source}:L{first}-{last} is not those lines; copy them"
                " word for word, with a `...` line for lines left out"
            )
    if "](../../concepts/" in text and not re.search(r"^Notes:.*\.\./concepts/", text, re.M):
        errors.append("put the note links on one line that starts with `Notes:`")
    return errors


def drift(root: Path, note: Path) -> str:
    """Return `note`'s path, then each cited file that changed since: its refs and its diff.

    Empty if none changed.

    Raises:
        OSError: the note cannot be read.
        ValueError: the note has bad front matter, or a code ref that does not resolve.
    """
    sources = read_front(note.read_text(encoding="utf-8"))[1]
    context = code_context(root)
    cited: dict[tuple[str, str], list[str]] = {}  # one diff per file, however many refs
    for source in sources:
        if source.kind == "code":
            # read_front checks only the format; a commit last to a rebase would crash the diff
            Source.model_validate(source.model_dump(), context=context)
            sha, path, _ = source.ref.split(":")
            cited.setdefault((sha, path), []).append(source.ref)
    changed = [
        "\n".join([*file_refs, diff])
        for (sha, path), file_refs in cited.items()
        if (diff := diff_since(root, sha, path))
    ]
    return "\n".join([f"# {note}", *changed]) if changed else ""


def check_refs(root: Path, paths: Sequence[Path]) -> int:
    """Check each Markdown file's code refs and shown code; return 1 with JSON errors, else 0."""
    errors = []
    for file in paths:
        try:
            text = file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            errors.append({"type": "value_error", "loc": [str(file)], "msg": str(e)})
            continue
        errors += [
            {"type": "value_error", "loc": [str(file)], "msg": msg}
            for msg in [*refs(root, text), *teaching_errors(root, text)]
        ]
    return fail(errors) if errors else 0


def report_drift(root: Path, notes: Sequence[Path]) -> int:
    """Print the drift report of every note; return 1 with every bad note as JSON, else 0."""
    errors, reports = [], []
    for note in notes:
        try:
            reports.append(drift(root, note))
        except (OSError, ValueError) as e:
            errors.append({"type": "value_error", "loc": [str(note)], "msg": str(e)})
    if errors:
        return fail(errors)
    print("\n".join(report for report in reports if report), end="")
    return 0


def main(argv: Sequence[str]) -> int:
    """Run one `code` subcommand on `--root`, reading code at `--rev`.

    Returns 1 with JSON errors for a bad rev or path, the error shape every CLI here prints.
    """
    parser = argparse.ArgumentParser(description="Digest a repo at one commit.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repo root")
    parser.add_argument("--rev", default="HEAD", help="commit to read; shown as its short SHA")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("tree", help="list every tracked path")
    sub.add_parser("files", help="print files line-numbered").add_argument("paths", nargs="+")
    sub.add_parser("refs", help="check code refs and shown code in Markdown files").add_argument(
        "files", nargs="+", type=Path
    )
    sub.add_parser("drift", help="show what changed in the code each note cites").add_argument(
        "notes", nargs="+", type=Path
    )
    hist = sub.add_parser("history", help="print messages of commits that touch paths")
    hist.add_argument("paths", nargs="+")
    hist.add_argument("--page", type=int, default=1, help="page to print; the header says how many")
    args = parser.parse_args(argv)
    if error := repo_error(args.root):
        return fail([{"type": "value_error", "loc": ["--root"], "msg": error}])

    if args.command == "refs":
        return check_refs(args.root, args.files)
    if args.command == "drift":
        return report_drift(args.root, args.notes)

    # resolve once, so every header cites the same commit even if HEAD moves mid-run
    rev = subprocess.run(
        ["git", "-C", str(args.root), "rev-parse", "--short", f"{args.rev}^{{commit}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if rev.returncode != 0:
        return fail([{"type": "value_error", "loc": ["--rev"], "msg": rev.stderr.strip()}])
    sha = rev.stdout.strip()

    if args.command == "history":
        try:
            print(history(args.root, sha, args.paths, args.page), end="")
        except ValueError as e:
            return fail([{"type": "value_error", "loc": ["paths"], "msg": str(e)}])
        return 0

    if args.command == "tree":
        print(tree(args.root, sha), end="")
        return 0

    try:
        print(files(args.root, sha, args.paths))
    except ValueError as e:
        return fail([{"type": "value_error", "loc": ["paths"], "msg": str(e)}])

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
