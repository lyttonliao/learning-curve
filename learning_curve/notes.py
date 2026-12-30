"""CLI: validate one session's Concept payloads and write them as notes in `docs/concepts/`."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from pydantic import TypeAdapter

from learning_curve.cli import PayloadError, load, session_markers
from learning_curve.code import code_context
from learning_curve.concept import plan_concept, write_concept
from learning_curve.errors import fail
from learning_curve.models import Concept


def main(argv: Sequence[str]) -> int:
    """Write a JSON list of Concepts (file or stdin) from session `--session`; print each path.

    With `--check`, runs every check and prints the paths it would write, writing nothing.
    All checks run before any write, so one bad concept writes no notes.

    Returns 0 on success, 1 with JSON errors on bad input or a failed write.
    """
    parser = argparse.ArgumentParser(description="Write one session's concepts as notes.")
    parser.add_argument("file", nargs="?", help="JSON file; reads stdin if omitted")
    parser.add_argument("--session", help="session id the concept comes from; omit if code-only")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="project root")
    parser.add_argument("--check", action="store_true", help="run every check, write nothing")
    args = parser.parse_args(argv)

    try:
        # no --session: an empty marker set, so every transcript ref fails
        markers = session_markers(args.root, args.session) if args.session else {"markers": {}}
        context = {**code_context(args.root), **markers}
        concepts = load(TypeAdapter(list[Concept]), args.file, context=context)
    except PayloadError as e:
        return fail(e.errors)

    missing = [
        {"type": "session_missing", "loc": [i, "session_ids"], "msg": f"lacks {args.session!r}"}
        for i, concept in enumerate(concepts)
        if args.session and args.session not in concept.session_ids
    ]
    if missing:
        return fail(missing)

    conflicts: list[dict[str, object]] = []
    targets: dict[Path, int] = {}  # note path -> index of the first concept writing it
    for i, concept in enumerate(concepts):
        try:
            path, _ = plan_concept(concept, args.root)
        except (OSError, ValueError) as e:  # taken slug, missing note, changed category or part
            conflicts.append({"type": "note_conflict", "loc": [i], "msg": str(e)})
            continue
        if path in targets:
            msg = f"same note as concept {targets[path]}: {path}"
            conflicts.append({"type": "duplicate_target", "loc": [i], "msg": msg})
        targets.setdefault(path, i)
    if conflicts:
        return fail(conflicts)
    if args.check:  # targets hold every note path the payload would write
        print("\n".join(str(p) for p in targets))
        return 0

    written: list[Path] = []
    for i, concept in enumerate(concepts):
        try:
            written.append(write_concept(concept, args.root))
        # the disk changed after pre-flight (TOCTOU), or a disk or permission failure
        except (OSError, ValueError) as e:
            conflict = isinstance(e, (FileExistsError, FileNotFoundError, ValueError))
            kind = "note_conflict" if conflict else "io_error"
            done = ", ".join(str(p) for p in written) or "none"
            return fail([{"type": kind, "loc": [i], "msg": f"{e}; already written: {done}"}])

    print("\n".join(str(p) for p in written))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
