---
title: "A compaction summary is model text in a user entry"
kind: "concept"
category: "Pipeline design"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "Only `transcript` filters it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "The summary stays in the digest; extraction credits the dev with statements and corrections the model wrote, producing wrong notes that are written without anyone noticing.", "grade": 2}, "centrality": {"reason": "A detail of Claude Code's transcript format.", "grade": 1}, "level": {"reason": "Tool gotcha: a harness-injected summary looks like user input; experience does not reliably teach it.", "grade": 1}}
session_ids: ["a58a1084-601e-4cd9-8979-d86f425c460e", "4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L259-286"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L190-257"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L305"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L365-371"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0026-drop-compaction-summaries-from-the-digest.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0028-detect-compaction-summaries-by-the-iscompactsummary-flag-not.md:L18-19"}, {"kind": "code", "ref": "6c3f50b:README.md:L61"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L56-61"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L61-68"}, {"kind": "commit", "ref": "9ddf164"}]
tags: ["transcript"]
---

# A compaction summary is model text in a user entry

## Explanation

After a context overflow, Claude Code injects a summary ("This session is being continued...") as an entry with `type: user` and `role: user`, so neither type nor author tells it from the dev's typing. The entry carries `isCompactSummary: true`, which the digest skips beside `isMeta`. The flag is undocumented: a rename leaks the summary back silently, and a fixture frozen from today's format keeps passing, so only a fresh real transcript catches it.

## Why it came up

Identifying the largest entry the clip had cut, then replacing the prefix check with the flag.

## Misconception

Thought the summary could be told apart by its author; the harness records it as `type: user`, `role: user`, so only the flag separates it.
