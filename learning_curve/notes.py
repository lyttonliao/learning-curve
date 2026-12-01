"""CLI: validate one session's Concept payloads and write them as notes in `docs/concepts/`."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from pydantic import TypeAdapter

from learning_curve.cli import PayloadError, fail, load
from learning_curve.concept import plan_concept, write_concept
from learning_curve.course import transcript_path
from learning_curve.models import Concept
from learning_curve.transcript import digest, markers


def main(argv: Sequence[str]) -> int:
    """Write a JSON list of Concepts (file or stdin) from session `--session`; print each path.

    Returns 0 on success, 1 with JSON errors on bad input or a failed write.
    """
    parser = argparse.ArgumentParser(description="Write one session's concepts as notes.")
    parser.add_argument("file", nargs="?", help="JSON file; reads stdin if omitted")
    parser.add_argument("--session", required=True, help="session id the concept comes from")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="project root")
    args = parser.parse_args(argv)

    try:
        path = transcript_path(args.root, args.session)
    except ValueError as e:
        return fail([{"type": "value_error", "loc": ["--session"], "msg": str(e)}])

    try:
        lines = markers(digest(path))
    except (OSError, UnicodeDecodeError) as e:
        return fail([{"type": "io_error", "loc": [], "msg": str(e)}])

    try:
        concepts = load(
            TypeAdapter(list[Concept]), args.file, context={"markers": {args.session: lines}}
        )
    except PayloadError as e:
        return fail(e.errors)

    missing = [
        {"type": "session_missing", "loc": [i, "session_ids"], "msg": f"lacks {args.session!r}"}
        for i, concept in enumerate(concepts)
        if args.session not in concept.session_ids
    ]
    if missing:
        return fail(missing)

    conflicts: list[dict[str, object]] = []
    targets: dict[Path, int] = {}  # note path -> index of the first concept writing it
    for i, concept in enumerate(concepts):
        try:
            path, _ = plan_concept(concept, args.root)
        except (OSError, ValueError) as e:  # taken slug, missing note, dropped section
            conflicts.append({"type": "note_conflict", "loc": [i], "msg": str(e)})
            continue
        if path in targets:
            msg = f"same note as concept {targets[path]}: {path}"
            conflicts.append({"type": "duplicate_target", "loc": [i], "msg": msg})
        targets.setdefault(path, i)
    if conflicts:
        return fail(conflicts)

    written = []
    for concept in concepts:
        try:
            written.append(write_concept(concept, args.root))
        except OSError as e:  # disk or permission failure after pre-flight
            return fail([{"type": "io_error", "loc": [], "msg": str(e)}])

    print("\n".join(str(p) for p in written))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
