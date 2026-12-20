"""Validate a Decision JSON payload, or print the Decision JSON Schema."""

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from pydantic import TypeAdapter

from learning_curve.cli import PayloadError, load, session_markers
from learning_curve.code import code_context
from learning_curve.errors import fail
from learning_curve.models import Decision


def load_decision(file: str | None, root: Path, session: str | None) -> Decision:
    """Load a Decision, checking a transcript ref against `session`'s digest entries and a code
    ref against git.

    Raises:
        PayloadError: bad input, or a transcript ref without `session` to check against it.
    """
    context = {**code_context(root), **(session_markers(root, session) if session else {})}
    decision = load(TypeAdapter(Decision), file, context=context)
    if decision.source.kind == "transcript" and not session:
        msg = f"required to check transcript ref {decision.source.ref!r}"
        raise PayloadError([{"type": "session_missing", "loc": ["--session"], "msg": msg}])
    return decision


def main(argv: Sequence[str]) -> int:
    """Validate a Decision payload (file or stdin) and print it normalized.

    Returns 0 when valid, 1 with JSON errors when not. `--schema` prints the JSON Schema
    instead. Returns the code rather than exiting, so tests can call it.
    """
    parser = argparse.ArgumentParser(description="Validate a Decision JSON payload.")
    parser.add_argument("file", nargs="?", help="JSON file; reads stdin if omitted")
    parser.add_argument("--schema", action="store_true", help="print JSON Schema")
    parser.add_argument("--session", help="session id a transcript ref cites; required for one")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="project root")
    args = parser.parse_args(argv)

    if args.schema:  # before any stdin read, which would hang without a pipe
        print(json.dumps(Decision.model_json_schema(), indent=2))
        return 0

    try:
        decision = load_decision(args.file, args.root, args.session)
    except PayloadError as e:
        return fail(e.errors)

    print(decision.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
