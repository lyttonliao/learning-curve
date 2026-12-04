"""Text helpers shared by the ADR and concept note writers."""

import json
import re

_NON_ALNUM = re.compile(r"[^a-z0-9]+")
_SLUG_MAX = 60


def slugify(title: str) -> str:
    """Return a lowercase, hyphenated filename slug of at most 60 chars, or untitled."""
    # shortcut: ASCII only, so accented letters are dropped; upgrade if non-English titles matter.
    slug = _NON_ALNUM.sub("-", title.lower()).strip("-")[:_SLUG_MAX].strip("-")
    return slug or "untitled"


def yaml_str(text: str) -> str:
    """Quote `text` as a YAML scalar, so `:` or `"` cannot break frontmatter."""
    return json.dumps(text, ensure_ascii=False)  # a JSON string is valid YAML
