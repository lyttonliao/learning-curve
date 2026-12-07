---
title: "A copied transcript may end in a half-written line"
kind: "debug"
category: "Pipeline design"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "`transcript` parses every line: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "The digest crashes on a session whose last line was cut; that session cannot be extracted until the reader skips bad lines.", "grade": 1}, "centrality": {"reason": "Edge case of input robustness (skip malformed line); a detail under parsing untrusted transcripts", "grade": 1}}
session_ids: ["a58a1084-601e-4cd9-8979-d86f425c460e"]
sources: [{"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L276"}]
tags: ["transcript", "jsonl"]
---

# A copied transcript may end in a half-written line

## Explanation

`SessionEnd` copies a transcript that may still be flushing, so its last line can be cut mid-JSON, and `json.loads` raises on it, crashing the digest. The spec says to skip a malformed line instead of crashing.

## Why it came up

Comparing the digest against the guide's Step 4 spec.
