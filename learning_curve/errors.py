"""The JSON error shape every CLI prints; a leaf module, so any module can import it."""

import json
from collections.abc import Mapping, Sequence

# Error dicts with `type`, `loc` and `msg`, the shape of Pydantic's `errors()`.
Errors = Sequence[Mapping[str, object]]


def fail(errors: Errors) -> int:
    """Print `errors` as JSON and return exit code 1."""
    print(json.dumps({"errors": errors}, indent=2))
    return 1
