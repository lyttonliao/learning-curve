---
title: "A copied transcript may end in a half-written line"
kind: "debug"
category: "Pipeline design"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "`transcript` parses every line: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "The digest crashes on a session whose last line was cut; that session cannot be extracted until the reader skips bad lines.", "grade": 1}, "centrality": {"reason": "Edge case of input robustness (skip malformed line); a detail under parsing untrusted transcripts", "grade": 1}, "level": {"reason": "Reading a file another process may still be writing and skipping a torn last line is a failure-mode concern.", "grade": 2}}
session_ids: ["a58a1084-601e-4cd9-8979-d86f425c460e", "4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L276"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L140-155"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L175"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0027-skip-only-malformed-jsonl-lines-in-the-digest-crash-on-other.md:L13-17"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L50-55"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L52-58"}, {"kind": "commit", "ref": "3a7fffc"}]
tags: ["transcript", "jsonl"]
---

# A copied transcript may end in a half-written line

## Explanation

`SessionEnd` copies a transcript that may still be flushing, so its last line can be cut mid-JSON and `json.loads` raises. The digest catches only `JSONDecodeError` and `continue`s: one bad line costs one entry, where `break` would drop every later line if the corrupt one sat mid-file. A non-UTF-8 file, a non-object line or a missing key still crash, since they mean the format changed.

## Why it came up

Comparing the digest against the guide's Step 4 spec, then skipping malformed lines.
