"""`.lc-course/` state: transcript copies and the queue of sessions awaiting extraction."""

import argparse
import datetime as dt
import itertools
import json
import re
import shutil
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from learning_curve.errors import fail
from learning_curve.paths import COURSE_DIR, DOCS_DIR
from learning_curve.text import yaml_str

_SESSION_ID = re.compile(r"[\w-]+")
LEVELS = ("beginner", "mid", "senior")  # position is the rubric level grade


def init(root: Path, level: str | None = None) -> None:
    """Opt `root` in to capture. Transcripts and staged payloads may hold secrets, and the
    level, picks, quiz log, notes, course and ADRs are one reader's: the whole folder is
    gitignored, by a `.gitignore` inside it so the project's own is never edited.

    Safe to re-run; `level` (one of LEVELS) is written only when given.
    """
    course = root / COURSE_DIR
    (course / "transcripts").mkdir(parents=True, exist_ok=True)
    (course / "staged").mkdir(exist_ok=True)
    (course / ".gitignore").write_text("*\n", encoding="utf-8")
    if level is not None:
        config = {"level": LEVELS.index(level)}
        (course / "config.json").write_text(json.dumps(config) + "\n", encoding="utf-8")


def _picks(course: Path) -> dict[str, set[str]]:
    """Return the reader's explicit picks, which beat the level default; no file, no picks.

    Raises:
        ValueError: selection.json is not `{"checked": [ids], "unchecked": [ids]}`.
    """
    path = course / "selection.json"
    hint = f"{path} is malformed; fix it, or delete it to drop every pick"
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except ValueError as e:  # JSONDecodeError and UnicodeDecodeError
        raise ValueError(f"{hint}: {e}") from e
    if not isinstance(data, dict):
        raise ValueError(hint)
    picks = {key: data.get(key, []) for key in ("checked", "unchecked")}
    if not all(isinstance(v, list) and all(isinstance(s, str) for s in v) for v in picks.values()):
        raise ValueError(hint)
    return {key: set(ids) for key, ids in picks.items()}


def sections(root: Path) -> list[tuple[str, int]]:
    """Return `(chapter/section, level grade)` per section, in reading order, from sections.txt.

    Raises:
        ValueError: a line is not an id and a level, an id is listed twice or has no file,
            or a section file is not listed.
    """
    course = root / DOCS_DIR / "course"
    lines = (course / "sections.txt").read_text(encoding="utf-8").splitlines()
    rows = {n: line.split() for n, line in enumerate(lines, 1) if line.strip()}
    ids = [row[0] for row in rows.values()]
    files = {f"{p.parent.name}/{p.stem}" for p in course.glob("*/*.md") if p.stem != "chapter"}
    shape = f"`<chapter>/<section> <{'|'.join(LEVELS)}>`"
    problems = [
        *(f"line {n} is not {shape}" for n, r in rows.items() if len(r) != 2 or r[1] not in LEVELS),
        *(f"{s} listed twice" for s in sorted({s for s in ids if ids.count(s) > 1})),
        *(f"{s} has no file" for s in sorted(set(ids) - files)),
        *(f"{s} is not listed" for s in sorted(files - set(ids))),
    ]
    if problems:
        raise ValueError(f"{course / 'sections.txt'}: {'; '.join(problems)}")
    return [(r[0], LEVELS.index(r[1])) for r in rows.values()]


def outline(root: Path) -> list[tuple[str, str, bool]]:
    """Return `(chapter, section, checked)` per section, in reading order.

    A section below the user's level starts unchecked: opt-in, never dropped.
    An explicit pick in `selection.json` beats the level default.

    Raises:
        FileNotFoundError: no `.lc-course/config.json`; `init --level` writes it.
        ValueError: config.json is malformed or its level is not 0-2.
    """
    config = root / COURSE_DIR / "config.json"
    hint = f"run `course init --level {'|'.join(LEVELS)}`"
    if not config.is_file():
        raise FileNotFoundError(f"{config} missing; {hint}")
    try:
        user = json.loads(config.read_text(encoding="utf-8"))["level"]
    except (ValueError, KeyError, TypeError):  # bad JSON, no key, non-object top level
        user = -1  # not None: keeps `user` an int for the level comparison below
    # type check: True and 1.0 compare equal to 1, so `in range` alone accepts them
    if type(user) is not int or user not in range(len(LEVELS)):
        raise ValueError(f"{config} has no valid level; {hint}")
    picks = _picks(root / COURSE_DIR)
    rows = []
    for section_id, grade in sections(root):
        chapter, _, section = section_id.partition("/")
        default = grade >= user
        checked = section_id in picks["checked"] or (
            default and section_id not in picks["unchecked"]
        )
        rows.append((chapter, section, checked))
    return rows


def pick(root: Path, ids: Sequence[str], checked: bool) -> None:
    """Record explicit picks; an id leaves the opposite list, so the two stay disjoint.

    Raises:
        ValueError: an id names no section, so the pick would silently do nothing.
    """
    unknown = set(ids) - {section_id for section_id, _ in sections(root)}
    if unknown:
        raise ValueError(f"no section named {', '.join(sorted(unknown))}")
    course = root / COURSE_DIR
    picks = _picks(course)
    add, drop = ("checked", "unchecked") if checked else ("unchecked", "checked")
    picks[add] |= set(ids)
    picks[drop] -= set(ids)
    data = {key: sorted(values) for key, values in picks.items()}
    (course / "selection.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


_SITE_ASSETS = Path(__file__).parent / "site"  # theme CSS and JS, copied into the docs_dir
_SITE_HEAD = """\
copyright: 'Generated by <a href="https://github.com/lyttonliao/learning-curve">learning-curve</a>,
    developed by Lytton Liao'
docs_dir: docs
site_dir: site
theme:
    font: false
    features:
        - navigation.footer
        - navigation.top
        - search.highlight
    palette:
        - media: "(prefers-color-scheme: light)"
          scheme: default
          toggle:
            icon: lucide/sun
            name: Switch to dark mode
        - media: "(prefers-color-scheme: dark)"
          scheme: slate
          toggle:
            icon: lucide/moon
            name: Switch to light mode
extra:
    generator: false
extra_css:
    - stylesheets/theme.css
extra_javascript:
    - javascripts/toc-progress.js
    - javascripts/external-links.js
    - javascripts/nav-state.js
    - javascripts/search-filters.js
    - javascripts/page-links.js
nav:"""


def _title(page: Path) -> str:
    """Return the page's first `# ` heading.

    Raises:
        ValueError: the page has no `# ` heading.
    """
    for line in page.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    raise ValueError(f"{page} has no `# ` title")


def site_config(root: Path) -> str:
    """Return mkdocs.yml text: a nav in reading order holding only the checked sections.

    The site is named after the project folder. The ADR table comes last. A chapter
    with no checked section is left out. Titles are quoted, so a `:` stays text.

    Raises:
        FileNotFoundError, ValueError: as `outline`, or a chapter.md has no title.
    """
    lines = [f"site_name: {yaml_str(root.resolve().name)}", _SITE_HEAD]
    for chapter, rows in itertools.groupby(outline(root), lambda r: r[0]):
        picked = [section for _, section, checked in rows if checked]
        if not picked:
            continue
        title = _title(root / DOCS_DIR / "course" / chapter / "chapter.md")
        lines.append(f"  - {yaml_str(title)}:")
        lines += [f"    - course/{chapter}/{page}.md" for page in ["chapter", *picked]]
    if _decision_pages(root):
        lines.append("  - decisions/index.md")
    return "\n".join(lines) + "\n"


def _decision_pages(root: Path) -> list[Path]:
    return sorted((root / DOCS_DIR / "decisions").glob("[0-9][0-9][0-9][0-9]-*.md"))


def decision_index(root: Path) -> str:
    """Return .lc-course/docs/decisions/index.md text: one table row per ADR, in number order.

    Raises:
        ValueError: an ADR has no `# ` title.
    """
    rows = [
        "# Decisions",
        "",
        "Every architecture decision record (ADR), in number order.",
        "",
        "| # | Decision | Status | Date |",
        "|---|---|---|---|",
    ]
    for page in _decision_pages(root):
        front = page.read_text(encoding="utf-8").split("\n---", 1)[0]
        fields = dict(re.findall(r'^(date|status): "?([^"\n]*)"?$', front, re.MULTILINE))
        number, _, title = _title(page).partition(". ")
        status = fields.get("status", "").replace("-by-", " by ")
        link = f"[{title.replace('|', chr(92) + '|')}]({page.name})"
        rows.append(f"| {number} | {link} | {status} | {fields.get('date', '')} |")
    return "\n".join(rows) + "\n"


def _queue_path(course: Path) -> Path:
    return course / "staged" / "queue.jsonl"


def transcript_path(root: Path, session_id: str) -> Path:
    """Return where `session_id`'s transcript copy lives under `root`.

    Raises:
        ValueError: `session_id` is not safe to use as a filename.
    """
    if not _SESSION_ID.fullmatch(session_id):  # it becomes a filename: block "../x"
        raise ValueError(f"bad session_id: {session_id!r}")
    return root / COURSE_DIR / "transcripts" / f"{session_id}.jsonl"


def _read_queue(queue: Path) -> list[dict[str, str]]:
    """Return queue entries in order; empty if there is no queue.

    Invalid lines are skipped, so one torn append cannot block every later call.
    """
    if not queue.is_file():
        return []
    entries = []
    with queue.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                # shortcut: that session stays unqueued, though its transcript is on disk;
                # upgrade to logging the line if sessions go missing.
                continue
    return entries


def _queued_ids(queue: Path) -> set[str]:
    return {e["session_id"] for e in _read_queue(queue)}


def _started_at(root: Path, session_id: str) -> dt.datetime:
    """Return the first `timestamp` in the session's transcript copy.

    Raises:
        OSError: the transcript copy is missing or unreadable.
        ValueError: it has no timestamp, or the first one is not ISO 8601.
    """
    with transcript_path(root, session_id).open(encoding="utf-8") as f:
        for line in f:
            try:
                stamp = json.loads(line).get("timestamp")
            except json.JSONDecodeError:
                continue
            if stamp:
                return dt.datetime.fromisoformat(stamp)
    raise ValueError(f"no timestamp in transcript of session {session_id!r}")


def pending(root: Path) -> list[str]:
    """Return the session ids awaiting extraction, ordered by when each session started.

    Queue order is not enough: a backfill queues many sessions in one go.

    Raises:
        OSError, ValueError: a queued session's start time cannot be read (see `_started_at`).
    """
    ids = [e["session_id"] for e in _read_queue(_queue_path(root / COURSE_DIR))]
    # dedupe in queue order: two hooks racing past session_end's queued check append an id twice
    return sorted(dict.fromkeys(ids), key=lambda sid: _started_at(root, sid))


def done(root: Path, ids: Sequence[str]) -> None:
    """Remove `ids` from the queue. Unknown ids are ignored."""
    queue = _queue_path(root / COURSE_DIR)
    if not queue.is_file():
        return
    keep = [e for e in _read_queue(queue) if e["session_id"] not in ids]
    # shortcut: not atomic, so a crash mid-write loses the queue; acceptable while transcripts
    # stay on disk, upgrade to write-temp-then-rename if that changes.
    queue.write_text("".join(json.dumps(e) + "\n" for e in keep), encoding="utf-8")


def append_jsonl(path: Path, entry: Mapping[str, object]) -> None:
    """Append `entry` as one JSON line to `path`, creating it if missing."""
    # Start a fresh line after a torn append, or this entry would be corrupted too.
    torn = path.is_file() and path.stat().st_size > 0 and not path.read_bytes().endswith(b"\n")
    with path.open("a", encoding="utf-8") as f:
        f.write(("\n" if torn else "") + json.dumps(entry) + "\n")


def session_end(payload: dict[str, str]) -> None:
    """Copy the session's transcript and queue it once. No-op unless `cwd` ran `init`.

    A resumed session re-copies its longer transcript but keeps its single queue entry.

    Raises:
        ValueError: `session_id` is not safe to use as a filename.
    """
    course = Path(payload["cwd"]) / COURSE_DIR
    if not course.is_dir():
        return
    session_id = payload["session_id"]
    shutil.copyfile(payload["transcript_path"], transcript_path(course.parent, session_id))
    queue = _queue_path(course)
    if session_id in _queued_ids(queue):
        return
    entry = {"session_id": session_id, "ended_at": dt.datetime.now(dt.UTC).isoformat()}
    append_jsonl(queue, entry)


@dataclass
class Args:
    """Parsed CLI arguments; argparse fills an instance, so mypy checks every `args.` read."""

    command: str = ""
    # argparse skips an option's default when the namespace already has the attribute
    root: Path = field(default_factory=Path.cwd)
    level: str | None = None
    ids: list[str] = field(default_factory=list)


def main(argv: Sequence[str]) -> int:
    """Run one subcommand: `init`, `session-end`, `queue`, `done`, `list`, `check`,
    `uncheck` or `site`.

    `session-end` always returns 0, so a broken hook cannot disturb session exit. Other
    failures return 1 with JSON errors.
    """
    parser = argparse.ArgumentParser(description="Manage the .lc-course/ session queue.")
    parser.add_argument("--root", type=Path, help="project root")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init").add_argument("--level", choices=LEVELS)
    sub.add_parser("session-end", help="SessionEnd hook; reads hook JSON on stdin")
    sub.add_parser("queue")
    sub.add_parser("done").add_argument("ids", nargs="+")
    sub.add_parser("list", help="sections by chapter; [ ] = left out or below your level")
    sub.add_parser("check", help="include these sections").add_argument("ids", nargs="+")
    sub.add_parser("uncheck", help="leave these sections out").add_argument("ids", nargs="+")
    sub.add_parser("site", help="write .lc-course/mkdocs.yml, the theme and the ADR table")
    args = parser.parse_args(argv, namespace=Args())

    if args.command == "session-end":
        try:
            session_end(json.load(sys.stdin))
        except Exception as e:  # fail open: log and exit 0
            stamp = dt.datetime.now(dt.UTC).isoformat()
            print(
                f"{stamp} learning-curve: session-end failed: {type(e).__name__}: {e}",
                file=sys.stderr,
            )
        return 0
    try:
        run(args)
    except OSError as e:
        return fail([{"type": "io_error", "loc": [], "msg": str(e)}])
    except ValueError as e:
        return fail([{"type": "value_error", "loc": [], "msg": str(e)}])
    return 0


def run(args: Args) -> None:
    """Run every subcommand but `session-end`; failures raise for `main` to report."""
    if args.command == "init":
        init(args.root, args.level)
    elif args.command == "queue":
        print("\n".join(pending(args.root)))
    elif args.command == "list":
        # groupby needs adjacent keys; sections.txt keeps a chapter's sections together
        for chapter, rows in itertools.groupby(outline(args.root), lambda r: r[0]):
            print(chapter)
            for _, section, checked in rows:
                print(f"  [{'x' if checked else ' '}] {chapter}/{section}")
    elif args.command in ("check", "uncheck"):
        pick(args.root, args.ids, checked=args.command == "check")
    elif args.command == "site":
        config = site_config(args.root)
        shutil.copytree(_SITE_ASSETS, args.root / DOCS_DIR, dirs_exist_ok=True)
        (args.root / COURSE_DIR / "mkdocs.yml").write_text(config, encoding="utf-8")
        # no home page, so the site root redirects to the first page in the nav
        first = re.search(r"^ +- (\S+)\.md$", config, re.MULTILINE)
        if first:
            url = first[1].removesuffix("index").rstrip("/") + "/"
            redirect = f'<meta http-equiv="refresh" content="0; url={url}">\n'
            (args.root / DOCS_DIR / "index.html").write_text(redirect, encoding="utf-8")
        if _decision_pages(args.root):
            index = args.root / DOCS_DIR / "decisions" / "index.md"
            index.write_text(decision_index(args.root), encoding="utf-8")
    else:
        done(args.root, args.ids)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
