---
title: "A citation can be well-formed and still point at nothing"
kind: "debug"
category: "Validating LLM output"
part: "project"
importance: 15
rubric: {"usage": {"reason": "The marker and code-ref checks run in `validate`, `adr`, `notes`, `code refs` and `code drift`, plus `pytest`: 6 of 17.", "grade": 2}, "gap_cost": {"reason": "Refs pass the regex but cite lines that are not entries, or past a file's end; notes link to the wrong text, found only when someone follows a citation, and every note must be re-cited.", "grade": 3}, "centrality": {"reason": "The core of the anti-hallucination check: the LLM's citations must point at real entries.", "grade": 3}, "level": {"reason": "Format validation differs from referential validation; a mid engineer learns a valid shape can point at nothing.", "grade": 1}}
session_ids: ["03bfbabe-f272-4cb9-9092-6cc7411f5dd5"]
sources: [{"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L146"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L163"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L83-99"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L186-192"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L88-94"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L295-304"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0008-reject-reversed-transcript-line-ranges.md:L13"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L203"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L66-99"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L66-100"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L68-70"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L41-53"}]
tags: ["citations", "llm"]
---

# A citation can be well-formed and still point at nothing

## Explanation

In the digest, `L<n>` marks a whole message, and one entry can span 60 lines. A hand extraction made 18 citation errors: 16 cited digest file lines such as `L410` instead of entry markers, and all 18 matched the ref regex. A format check cannot catch this; each cited `L<n>` must be checked against the set of markers in that session's digest. Code refs get the same check: the file must exist at the SHA and the last cited line must be within its line count.

## Why it came up

Spot-checking the citations of the first extraction spike. The code-ref check in `Source.check_code_ref_exists` applies the same rule to `<sha>:<path>:L<n>` refs.
