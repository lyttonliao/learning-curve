---
title: "Comments say what a function does, not how"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "Comments do not run in any entry point.", "grade": 0}, "gap_cost": {"reason": "Docstrings narrate the implementation and go stale; a reader is misled when changing code, fixed by rewriting the comments.", "grade": 1}, "centrality": {"reason": "Opens the section on writing reviewable code.", "grade": 2}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L173"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L241"}]
tags: ["docs", "design"]
---

# Comments say what a function does, not how

## Explanation

Docstrings on every class and function state what it does and returns, hiding the implementation; inline comments are kept for non-obvious whys, such as why `--schema` is checked first or why `include_context=False`. This follows *A Philosophy of Software Design* (John Ousterhout): deep modules with simple interfaces, and comments that describe the interface.

## Why it came up

The dev asked to document functions in the spirit of a programming book they had read.
