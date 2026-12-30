---
title: "Comments say what a function does, not how"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "Comments do not run in any entry point.", "grade": 0}, "gap_cost": {"reason": "Docstrings narrate the implementation and go stale; a reader is misled when changing code, fixed by rewriting the comments.", "grade": 1}, "centrality": {"reason": "Opens the section on writing reviewable code.", "grade": 2}, "level": {"reason": "Docstrings state the contract, not the implementation; a mid-level code habit.", "grade": 1}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6", "4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L173"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L241"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L1006"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L1131"}, {"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L124-131"}, {"kind": "commit", "ref": "2d973ea"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L59-69"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L93-98"}, {"kind": "commit", "ref": "93e1267"}]
tags: ["docs", "design"]
---

# Comments say what a function does, not how

## Explanation

Docstrings state the contract: what a function returns, raises and guarantees, hiding the implementation. Example: `write_concept` promises it never overwrites a note, not how mode `"x"` does it. `Raises:` sections appear only where callers must handle the exception. Inline comments are kept for non-obvious whys. This follows *A Philosophy of Software Design* (John Ousterhout): deep modules with simple interfaces.

## Why it came up

The dev asked to document functions in the spirit of a programming book, and later to tighten docstrings to the significant details.
