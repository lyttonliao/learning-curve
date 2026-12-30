"""`quiz` CLI: append graded answers to `.course/quiz.jsonl` and derive each note's state."""

import argparse
import datetime as dt
import re
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from pydantic import TypeAdapter, ValidationError

from learning_curve.cli import PayloadError, load
from learning_curve.concept import read_front
from learning_curve.course import append_jsonl, outline
from learning_curve.errors import fail
from learning_curve.models import Answer, AnswerRecord


def record(root: Path, answer: Answer) -> AnswerRecord:
    """Stamp `answer` with today's date and HEAD's full SHA, then append it to the log.

    Raises:
        subprocess.CalledProcessError: `root` is not a git repo or has no commits.
        OSError: `.course/` is missing (no `init`) or unwritable.
    """
    head = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    entry = AnswerRecord(**answer.model_dump(), date=dt.date.today(), commit=head)
    append_jsonl(root / ".course" / "quiz.jsonl", entry.model_dump(mode="json"))
    return entry


def status(root: Path) -> dict[str, str]:
    """Map each quizzed note to its latest verdict; later lines win. No log, no notes.

    Invalid lines are skipped, so one torn append cannot block every later call.
    """
    log = root / ".course" / "quiz.jsonl"
    if not log.is_file():
        return {}
    latest: dict[str, str] = {}
    for line in log.read_text(encoding="utf-8").splitlines():
        try:
            entry = AnswerRecord.model_validate_json(line)
        except ValidationError:
            continue
        for note in entry.notes:
            latest[note] = entry.verdict
    return latest


_NOTE_LINK = re.compile(r"\]\(\.\./\.\./concepts/([^)/]+)\.md\)")


def queue(root: Path) -> list[str]:
    """Return note slugs to quiz: linked from checked sections, not passed, usage above 0,
    highest importance first; ties keep reading order.

    Raises:
        FileNotFoundError: a `Notes:` link names a missing note, or `init` never ran.
        ValueError: a linked note's front matter is malformed.
    """
    course = root / "docs" / "course"
    slugs: dict[str, None] = {}  # dict keeps first-seen order and drops repeats
    for chapter, section, checked in outline(root):
        if not checked:
            continue
        text = (course / chapter / f"{section}.md").read_text(encoding="utf-8")
        for line in text.splitlines():
            if line.startswith("Notes:"):
                slugs.update(dict.fromkeys(_NOTE_LINK.findall(line)))
    passed = {note for note, verdict in status(root).items() if verdict == "pass"}
    notes = root / "docs" / "concepts"
    rubrics = {
        slug: read_front((notes / f"{slug}.md").read_text(encoding="utf-8"))[4]
        for slug in slugs
        if slug not in passed
    }
    kept = [slug for slug, rubric in rubrics.items() if rubric.usage.grade > 0]
    return sorted(kept, key=lambda slug: rubrics[slug].importance, reverse=True)


def main(argv: Sequence[str]) -> int:
    """Run `record` (validate a staged Answer from a file or stdin, log it, print the record),
    `status` (print each quizzed note's latest verdict), or `next` (print notes to quiz).

    Failures return 1 with JSON errors.
    """
    parser = argparse.ArgumentParser(description="Record and report quiz answers.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="project root")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("record", help="log one graded answer").add_argument("file", nargs="?")
    sub.add_parser("status", help="each quizzed note's latest verdict")
    sub.add_parser("next", help="notes to quiz, most important first")
    args = parser.parse_args(argv)

    try:
        if args.command == "next":
            print("\n".join(queue(args.root)))
        elif args.command == "status":
            for note, verdict in sorted(status(args.root).items()):
                print(f"{verdict:7} {note}")
        else:
            print(record(args.root, load(TypeAdapter(Answer), args.file)).model_dump_json())
    except PayloadError as e:
        return fail(e.errors)
    except subprocess.CalledProcessError as e:
        return fail([{"type": "git_error", "loc": [], "msg": e.stderr.strip()}])
    except OSError as e:
        return fail([{"type": "io_error", "loc": [], "msg": str(e)}])
    except ValueError as e:
        return fail([{"type": "value_error", "loc": [], "msg": str(e)}])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
