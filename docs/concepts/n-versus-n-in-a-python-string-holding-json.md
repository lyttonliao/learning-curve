---
title: "`\\n` versus `\\\\n` in a Python string holding JSON"
kind: "debug"
category: "Python language"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "JSONL fixtures in the test suite: `pytest`, 1 of 17.", "grade": 1}, "gap_cost": {"reason": "A fixture line turns invalid, the reader skips it, and the test passes without running its case; the bug it should catch ships, until someone rereads the test.", "grade": 2}, "centrality": {"reason": "A detail inside the section on test fixtures.", "grade": 1}, "level": {"reason": "Two escape layers, Python then JSON; a mid-level gotcha.", "grade": 1}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L292"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L294-305"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L363"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L71-80"}]
tags: ["python", "json", "testing"]
---

# `\n` versus `\\n` in a Python string holding JSON

## Explanation

Two escape layers: Python first, then JSON. In a normal Python string, `\n` becomes a real newline; inside a JSON string a raw newline is invalid, and in a JSONL fixture it also splits the line and shifts every `L<n>`. `\\n` writes backslash-n into the file, which `json.loads` turns into a newline. A stray `}}\\n` instead of `}}\n` made a fixture line invalid, the malformed-line skip dropped it, and the test passed without exercising its case.

## Why it came up

Quiz on the escaped newline in a test fixture, then a typo found while committing chunk 7b.

## Misconception

Thought the double escape was for readability and to keep the LLM from misreading the text; it is Python's escape layer on top of JSON's.
