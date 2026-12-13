---
title: "`raise X from e` marks a deliberate translation"
kind: "concept"
category: "Python language"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`load` translates errors this way for `validate`, `adr` and `notes`: 3 of 9.", "grade": 2}, "gap_cost": {"reason": "Dev raises without `from`; ruff B904 fails at once, or a traceback reads as a handler bug and sends debugging the wrong way.", "grade": 1}, "centrality": {"reason": "A detail inside the section on exceptions.", "grade": 1}, "level": {"reason": "raise X from e for explicit exception chaining is mid-level Python.", "grade": 1}}
session_ids: ["ab791f4a-3336-4b30-b1cf-3b5673dfb643"]
sources: [{"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L496-530"}]
tags: ["python", "errors"]
---

# `raise X from e` marks a deliberate translation

## Explanation

Any exception raised inside an `except` block gets `__context__`, and the traceback says "During handling of the above exception, another exception occurred": the wording for a crashed handler, such as a typo `NameError`. `raise X from e` sets `__cause__` and prints "direct cause", marking it deliberate. `from None` hides the original: use it when it is redundant or leaks secrets, such as a connection string. Ruff B904 requires one or the other.

## Why it came up

The dev asked why `raise ... from e` must be written out and when not to use it.
