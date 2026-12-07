---
title: "Quote YAML frontmatter strings with `json.dumps`"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`adr` and `notes` write frontmatter: 2 of 9.", "grade": 2}, "gap_cost": {"reason": "A Claude title with a colon breaks one ADR's frontmatter, caught when it is read back and fixed by quoting.", "grade": 2}, "centrality": {"reason": "Serialization-injection detail for one format", "grade": 1}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L539-557"}]
tags: ["yaml", "adr"]
---

# Quote YAML frontmatter strings with `json.dumps`

## Explanation

An unquoted YAML value can be read as syntax: `title: Use uv: fast` errors on the second colon, `#` starts a comment, and `yes`, `null` or `1.0` become a boolean, null or number. A JSON string is also a valid YAML double-quoted scalar, so `json.dumps(text, ensure_ascii=False)` quotes safely without a YAML library. `date` is left unquoted because it is validated digits and hyphens; every other string is quoted as policy, so safety does not depend on remembering which fields are validated.

## Why it came up

Step 2 pre-check and quiz on rendering ADR frontmatter.

## Misconception

Thought both questions had one answer, that text which may hold syntax characters is quoted; `date` is unquoted because it cannot hold them, and `status` is quoted as a policy though validated.
