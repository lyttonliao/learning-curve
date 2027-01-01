"""`quiz` CLI: append graded answers to `.lc-course/quiz.jsonl` and derive each note's state."""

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
from learning_curve.paths import COURSE_DIR, DOCS_DIR


def record(root: Path, answer: Answer) -> AnswerRecord:
    """Stamp `answer` with today's date and HEAD's full SHA, then append it to the log.

    Raises:
        subprocess.CalledProcessError: `root` is not a git repo or has no commits.
        OSError: `.lc-course/` is missing (no `init`) or unwritable.
    """
    head = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    entry = AnswerRecord(**answer.model_dump(), date=dt.date.today(), commit=head)
    append_jsonl(root / COURSE_DIR / "quiz.jsonl", entry.model_dump(mode="json"))
    return entry


def status(root: Path) -> dict[str, str]:
    """Map each quizzed note to its latest verdict; later lines win. No log, no notes.

    Invalid lines are skipped, so one torn append cannot block every later call.
    """
    log = root / COURSE_DIR / "quiz.jsonl"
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


def queue(root: Path) -> list[tuple[str, list[str]]]:
    """Return `(section id, eligible note slugs)` per checked section, most important first.

    Eligible: not passed, usage above 0, and not already eligible in an earlier section.
    Slugs sort by importance, sections by their top slug; ties keep reading order.

    Raises:
        FileNotFoundError: a `Notes:` link names a missing note, or `init` never ran.
        ValueError: a linked note's front matter is malformed.
    """
    course = root / DOCS_DIR / "course"
    links: dict[str, list[str]] = {}
    for chapter, section, checked in outline(root):
        if checked:
            lines = (course / chapter / f"{section}.md").read_text(encoding="utf-8").splitlines()
            notes_lines = [line for line in lines if line.startswith("Notes:")]
            links[f"{chapter}/{section}"] = [
                s for line in notes_lines for s in _NOTE_LINK.findall(line)
            ]
    passed = {note for note, verdict in status(root).items() if verdict == "pass"}
    notes = root / DOCS_DIR / "concepts"
    rubrics = {
        slug: read_front((notes / f"{slug}.md").read_text(encoding="utf-8"))[4]
        for slugs in links.values()
        for slug in slugs
        if slug not in passed
    }
    seen: set[str] = set()
    groups = []
    for section_id, slugs in links.items():
        eligible = [
            s
            for s in dict.fromkeys(slugs)
            if s in rubrics and s not in seen and rubrics[s].usage.grade > 0
        ]
        seen.update(eligible)
        if eligible:
            groups.append(
                (section_id, sorted(eligible, key=lambda s: rubrics[s].importance, reverse=True))
            )
    return sorted(groups, key=lambda group: rubrics[group[1][0]].importance, reverse=True)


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
            for section_id, slugs in queue(args.root):
                print(f"{section_id}: {' '.join(slugs)}")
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
