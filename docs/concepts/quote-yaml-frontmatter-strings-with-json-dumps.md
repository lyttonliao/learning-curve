---
title: "Quote YAML frontmatter strings with `json.dumps`"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`adr` and `notes` write frontmatter: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "A Claude title with a colon breaks one ADR's frontmatter, caught when it is read back and fixed by quoting.", "grade": 2}, "centrality": {"reason": "Serialization-injection detail for one format", "grade": 1}, "level": {"reason": "Unquoted YAML values parse as syntax; quote via JSON strings; gotcha.", "grade": 1}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e", "ab791f4a-3336-4b30-b1cf-3b5673dfb643"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L539-557"}, {"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L138-177"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0045-write-frontmatter-lists-as-json-instead-of-adding-a-yaml-par.md:L18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0045-write-frontmatter-lists-as-json-instead-of-adding-a-yaml-par.md:L26"}, {"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L12-24"}, {"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L50-51"}, {"kind": "code", "ref": "6c3f50b:learning_curve/adr.py:L36-41"}, {"kind": "code", "ref": "6c3f50b:learning_curve/text.py:L17-19"}]
tags: ["yaml", "adr"]
---

# Quote YAML frontmatter strings with `json.dumps`

## Explanation

An unquoted YAML value can be read as syntax: `title: Use uv: fast` errors, `#` starts a comment, and `yes` or `1.0` become a boolean or number. A JSON string is a valid YAML double-quoted scalar, so `json.dumps` quotes safely without a YAML library. JSON escapes newlines, so every value stays on one line, and lists and maps written as JSON read back with `json.loads`: `read_front` splits each line at its first `": "`. Every string is quoted as policy.

## Why it came up

Writing the ADR renderer, then reading a note's lists back for updates.

## Misconception

Thought both questions had one answer, that text which may hold syntax characters is quoted; `date` is unquoted because it cannot hold them, and `status` is quoted as a policy though validated.
