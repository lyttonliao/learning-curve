---
title: "A truncation marker should say how much was cut"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 4
rubric: {"usage": {"reason": "Only `transcript` clips entries: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "With a bare ellipsis Claude treats a clipped entry as complete and states a rationale the cut text contradicted; caught in review or not at all.", "grade": 2}, "centrality": {"reason": "A detail inside sizing model input.", "grade": 1}, "level": {"reason": "A truncation marker should quantify what was cut so consumers can judge missing data.", "grade": 1}}
session_ids: ["a58a1084-601e-4cd9-8979-d86f425c460e"]
sources: [{"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L159"}, {"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L234"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0023-cap-each-digest-entry-at-2-000-characters-keeping-the-head.md:L18"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L27-35"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L46-49"}]
tags: ["transcript", "llm"]
---

# A truncation marker should say how much was cut

## Explanation

`_clip` ends a long entry with `[...cut 14462 chars...]`, not a bare ellipsis. The count tells Claude how much evidence is missing: 5 characters means nothing material, 14k means most of the message is gone and any inferred rationale is unverified. With the `L<n>` header, Claude can read that transcript line for the full text. A bare `...` looks stylistic.

## Why it came up

Quiz on the `_clip` marker.
