"""`.course/` state: transcript copies and the queue of sessions awaiting extraction."""

import argparse
import datetime as dt
import json
import re
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path

from learning_curve.concept import read_front

_COURSE_DIR = ".course"
_SESSION_ID = re.compile(r"[\w-]+")
LEVELS = ("beginner", "mid", "senior", "staff")  # position is the rubric level grade


def init(root: Path, level: str | None = None) -> None:
    """Opt `root` in to capture. Transcripts and staged payloads may hold secrets, and the
    level in config.json is per reader: all gitignored.

    Safe to re-run; `level` (one of LEVELS) is written only when given.
    """
    course = root / _COURSE_DIR
    (course / "transcripts").mkdir(parents=True, exist_ok=True)
    (course / "staged").mkdir(exist_ok=True)
    (course / ".gitignore").write_text("transcripts/\nstaged/\nconfig.json\n", encoding="utf-8")
    if level is not None:
        config = {"level": LEVELS.index(level)}
        (course / "config.json").write_text(json.dumps(config) + "\n", encoding="utf-8")


def split(root: Path) -> tuple[list[str], list[str]]:
    """Return note slugs for the course and for basics, each sorted.

    Basics holds notes below the user's level: opt-in, never dropped.

    Raises:
        FileNotFoundError: no `.course/config.json`; `init --level` writes it.
        ValueError: config.json is malformed or its level is not 0-3.
    """
    config = root / _COURSE_DIR / "config.json"
    hint = f"run `course init --level {'|'.join(LEVELS)}`"
    if not config.is_file():
        raise FileNotFoundError(f"{config} missing; {hint}")
    try:
        user = json.loads(config.read_text(encoding="utf-8"))["level"]
    except (ValueError, KeyError, TypeError):  # bad JSON, no key, non-object top level
        user = -1  # not None: keeps `user` an int for the `level < user` below
    if user not in range(len(LEVELS)):
        raise ValueError(f"{config} has no valid level; {hint}")
    core: list[str] = []
    basics: list[str] = []
    for path in sorted((root / "docs" / "concepts").glob("*.md")):
        level = read_front(path.read_text(encoding="utf-8"))[4].level.grade
        (basics if level < user else core).append(path.stem)
    return core, basics


def _queue_path(course: Path) -> Path:
    return course / "staged" / "queue.jsonl"


def transcript_path(root: Path, session_id: str) -> Path:
    """Return where `session_id`'s transcript copy lives under `root`.

    Raises:
        ValueError: `session_id` is not safe to use as a filename.
    """
    if not _SESSION_ID.fullmatch(session_id):  # it becomes a filename: block "../x"
        raise ValueError(f"bad session_id: {session_id!r}")
    return root / _COURSE_DIR / "transcripts" / f"{session_id}.jsonl"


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
    ids = [e["session_id"] for e in _read_queue(_queue_path(root / _COURSE_DIR))]
    return sorted(ids, key=lambda sid: _started_at(root, sid))


def done(root: Path, ids: Sequence[str]) -> None:
    """Remove `ids` from the queue. Unknown ids are ignored."""
    queue = _queue_path(root / _COURSE_DIR)
    if not queue.is_file():
        return
    keep = [e for e in _read_queue(queue) if e["session_id"] not in ids]
    # shortcut: not atomic, so a crash mid-write loses the queue; acceptable while transcripts
    # stay on disk, upgrade to write-temp-then-rename if that changes.
    queue.write_text("".join(json.dumps(e) + "\n" for e in keep), encoding="utf-8")


def session_end(payload: dict[str, str]) -> None:
    """Copy the session's transcript and queue it once. No-op unless `cwd` ran `init`.

    A resumed session re-copies its longer transcript but keeps its single queue entry.

    Raises:
        ValueError: `session_id` is not safe to use as a filename.
    """
    course = Path(payload["cwd"]) / _COURSE_DIR
    if not course.is_dir():
        return
    session_id = payload["session_id"]
    shutil.copyfile(payload["transcript_path"], transcript_path(course.parent, session_id))
    queue = _queue_path(course)
    if session_id in _queued_ids(queue):
        return
    entry = {"session_id": session_id, "ended_at": dt.datetime.now(dt.UTC).isoformat()}
    # Start a fresh line after a torn append, or this entry would be corrupted too.
    torn = queue.is_file() and queue.stat().st_size > 0 and not queue.read_bytes().endswith(b"\n")
    with queue.open("a", encoding="utf-8") as f:
        f.write(("\n" if torn else "") + json.dumps(entry) + "\n")


def main(argv: Sequence[str]) -> None:
    """Run one subcommand: `init`, `session-end`, `queue`, `done` or `list`.

    `session-end` never raises, so a broken hook cannot disturb session exit. Other failures
    raise and set the exit code.
    """
    parser = argparse.ArgumentParser(description="Manage the .course/ session queue.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="project root")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init").add_argument("--level", choices=LEVELS)
    sub.add_parser("session-end", help="SessionEnd hook; reads hook JSON on stdin")
    sub.add_parser("queue")
    sub.add_parser("done").add_argument("ids", nargs="+")
    sub.add_parser("list", help="notes for the main course, then basics")
    args = parser.parse_args(argv)

    if args.command == "session-end":
        try:
            session_end(json.load(sys.stdin))
        except Exception as e:  # fail open: log and exit 0
            stamp = dt.datetime.now(dt.UTC).isoformat()
            print(
                f"{stamp} learning-curve: session-end failed: {type(e).__name__}: {e}",
                file=sys.stderr,
            )
        return
    if args.command == "init":
        init(args.root, args.level)
    elif args.command == "queue":
        print("\n".join(pending(args.root)))
    elif args.command == "list":
        core, basics = split(args.root)
        print("\n".join(["main:", *core, "", "basics:", *basics]))
    else:
        done(args.root, args.ids)


if __name__ == "__main__":
    main(sys.argv[1:])
