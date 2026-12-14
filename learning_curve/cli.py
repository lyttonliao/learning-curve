"""Input and error helpers shared by the CLIs."""

import json
import subprocess
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from pydantic import TypeAdapter, ValidationError

from learning_curve.course import transcript_path
from learning_curve.transcript import digest, markers

# Error dicts with `type`, `loc` and `msg`, the shape of Pydantic's `errors()`.
Errors = Sequence[Mapping[str, object]]


class PayloadError(Exception):
    """A payload that could not be read or validated; `errors` is ready for `fail`."""

    def __init__(self, errors: Errors) -> None:
        super().__init__(f"{len(errors)} error(s)")
        self.errors = errors


def fail(errors: Errors) -> int:
    """Print `errors` as JSON and return exit code 1."""
    print(json.dumps({"errors": errors}, indent=2))
    return 1


def load[T](adapter: TypeAdapter[T], file: str | None, context: dict[str, Any] | None = None) -> T:
    """Read a JSON payload from `file`, or stdin if None, and validate it with `adapter`.

    Raises:
        PayloadError: `io_error`, `json_invalid`, or Pydantic's errors.
    """
    try:
        text = Path(file).read_text(encoding="utf-8") if file else sys.stdin.read()
        return adapter.validate_python(json.loads(text), context=context)
    except (OSError, UnicodeDecodeError) as e:
        raise PayloadError([{"type": "io_error", "loc": [], "msg": str(e)}]) from e
    except json.JSONDecodeError as e:
        raise PayloadError([{"type": "json_invalid", "loc": [], "msg": str(e)}]) from e
    except ValidationError as e:
        # Without context: `ctx` can hold exception objects that json.dumps rejects.
        raise PayloadError(e.errors(include_url=False, include_context=False)) from e


def session_markers(root: Path, session: str) -> dict[str, Any]:
    """Build the validation context that checks one session's transcript refs.

    Raises:
        PayloadError: `value_error` for a bad session id, `io_error` for an unreadable transcript.
    """
    try:
        path = transcript_path(root, session)
    except ValueError as e:
        raise PayloadError([{"type": "value_error", "loc": ["--session"], "msg": str(e)}]) from e

    try:
        return {"markers": {session: markers(digest(path))}}
    except (OSError, UnicodeDecodeError) as e:
        raise PayloadError([{"type": "io_error", "loc": [], "msg": str(e)}]) from e


def code_context(root: Path) -> dict[str, Any]:
    """Build the validation context that checks code refs against `root`'s git history."""

    def line_count(sha: str, path: str) -> int | None:
        # cat-file blob, not show: show prints a directory listing for a tree and exits 0
        blob = subprocess.run(
            ["git", "-C", str(root), "cat-file", "blob", f"{sha}:{path}"],
            capture_output=True,
            check=False,
        )
        return len(blob.stdout.splitlines()) if blob.returncode == 0 else None

    return {"line_count": line_count}
