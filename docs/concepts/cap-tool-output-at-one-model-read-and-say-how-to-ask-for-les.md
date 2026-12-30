---
title: "Cap tool output at one model read, and say how to ask for less"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 6
rubric: {"usage": {"reason": "`code files` and `code history`, plus `pytest`: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Uncapped, a harvest asks for a whole package; the read overflows context or triggers compaction mid-harvest, and the area must be rerun.", "grade": 2}, "centrality": {"reason": "A detail inside sizing model input.", "grade": 1}, "level": {"reason": "Bounding a tool's output to the consumer's budget, with an actionable error, is learned shipping LLM tools.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "ba4bfb7"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L83"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L113-116"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L66-70"}]
tags: ["context-window", "llm"]
---

# Cap tool output at one model read, and say how to ask for less

## Explanation

`_MAX_CHARS = 100_000` is one model read. `files` refuses output past it with `ask for fewer files`, so the model splits its request instead of receiving a digest that looks complete and is not; the error names both the size and the fix. `history` pages instead, since commits have a natural order to continue from.

## Why it came up

`code files` and `code history` print straight into the model's context; the comment on `_MAX_CHARS` ties the cap to one read, and commit ba4bfb7 adds it with the digest.
