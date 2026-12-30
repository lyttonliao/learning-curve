---
title: "Brackets continue a line; adjacent strings join"
kind: "concept"
category: "Python language"
part: "fundamentals"
importance: 1
rubric: {"usage": {"reason": "Long fixture strings in the test suite are built this way: `pytest`, 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Ruff flags the long line with E501 on the first check; fixed by splitting the literal.", "grade": 1}, "centrality": {"reason": "A footnote: syntax AI wraps correctly unaided.", "grade": 0}, "level": {"reason": "Implicit line continuation and adjacent string concatenation are beginner Python.", "grade": 0}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L193-198"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L203-228"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L52-58"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L61-68"}]
tags: ["python", "syntax"]
---

# Brackets continue a line; adjacent strings join

## Explanation

Inside `()`, `[]` or `{}`, a Python statement continues on the next line with no marker, and adjacent string literals are concatenated at compile time: `'{"a": ' '1}'` is one string. Together they wrap a long test string under the 100-column limit. A trailing backslash also continues a line, but a space after it is a syntax error. `ruff format` wraps code but never splits a string.

## Why it came up

The dev asked how to break a line that is too long.
