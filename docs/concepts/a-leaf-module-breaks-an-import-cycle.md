---
title: "A leaf module breaks an import cycle"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Every CLI imports `fail` from `errors`, so all 16 commands and pytest load it: 17 of 17.", "grade": 3}, "gap_cost": {"reason": "Importing `fail` from `cli` in `course` raises `ImportError` on the first run of any command; found at once, fixed by moving the function.", "grade": 1}, "centrality": {"reason": "A detail inside module layout.", "grade": 1}, "level": {"reason": "Circular imports and the leaf-module fix are learned shipping features in Python.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/errors.py:L1-13"}, {"kind": "commit", "ref": "ad5859f"}, {"kind": "commit", "ref": "d79481d"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0098-every-cli-main-returns-an-exit-code-course-included.md:L26"}]
tags: ["python", "imports"]
---

# A leaf module breaks an import cycle

## Explanation

A leaf module imports nothing from its own package, so any module can import it without forming a cycle. `cli` imports `course` and `transcript`; once they needed `fail`, importing it from `cli` would make `course` import `cli`, which imports `course`. Python then hands one side a half-initialized module, and a `from ... import` fails with `ImportError`. `learning_curve.errors` imports only `json` and `collections.abc`, so moving `fail` and `Errors` there removes the cycle.

## Why it came up

The commit that made every CLI return exit codes moved `fail` and `Errors` to `errors.py` because `cli` imports `course` and `transcript` and they now need `fail`; `slugify` and `yaml_str` moved to `text` earlier so `concept` no longer imports the ADR CLI.
