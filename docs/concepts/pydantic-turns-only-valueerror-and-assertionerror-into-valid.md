---
title: "Pydantic turns only `ValueError` and `AssertionError` into validation errors"
kind: "debug"
category: "Validating LLM output"
part: "tools"
importance: 3
rubric: {"usage": {"reason": "Code refs are validated in `validate`, `adr`, `notes`, `code refs` and `code drift`, plus `pytest`: 6 of 17.", "grade": 2}, "gap_cost": {"reason": "A lookup raises `OSError` or `KeyError` inside a validator; the CLI prints a traceback the model cannot parse, seen on the first such run and fixed by re-raising as `ValueError`.", "grade": 1}, "centrality": {"reason": "A detail inside validating against outside state.", "grade": 1}, "level": {"reason": "Which exceptions a validator may raise is a Pydantic gotcha experience does not reliably teach.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "53ced65"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L74-78"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L147-151"}]
tags: ["pydantic", "error-handling"]
---

# Pydantic turns only `ValueError` and `AssertionError` into validation errors

## Explanation

Inside a validator, Pydantic catches `ValueError` and `AssertionError` and lists them in the `ValidationError`; any other exception propagates unchanged. `FileNotFoundError` is an `OSError`, so a missing `git` raised by `subprocess.run` inside `check_code_ref_exists` crashed `validate`, `notes` and `code refs` with a traceback instead of JSON. Now `line_count` checks for git first and raises `ValueError` with the reason, which reaches the caller as one JSON error per ref.

## Why it came up

The code-ref validator shells out to git through `line_count`; commit 53ced65 states that the uncaught `FileNotFoundError` left every CLI with no JSON.
