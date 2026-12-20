---
title: "Collect every input's errors before failing, so one bad file hides nothing"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`code refs` and `notes` (its conflict pre-flight collects every concept's error): 2 of 15.", "grade": 2}, "gap_cost": {"reason": "A missing first file stops the run; the other files' bad refs appear only on later runs; a local fix.", "grade": 1}, "centrality": {"reason": "A detail of reporting errors to the model.", "grade": 1}, "level": {"reason": "Error accumulation versus fail-fast is learned shipping validators and CLIs.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "47ef354:learning_curve/code.py:L109-121"}, {"kind": "code", "ref": "47ef354:tests/test_code.py:L110-112"}, {"kind": "code", "ref": "47ef354:learning_curve/notes.py:L47-60"}, {"kind": "commit", "ref": "bbb3993"}]
tags: ["error-handling"]
---

# Collect every input's errors before failing, so one bad file hides nothing

## Explanation

`code refs` loops over files, appends each file's errors to one list, and on an unreadable file appends a `value_error` naming the file and `continue`s to the next. It fails once at the end with every error. Raising on the first problem (fail-fast) would show one error per run. Accumulate when the caller fixes all errors in one pass; fail fast when a later step needs the earlier one to succeed.

## Why it came up

`code refs` checks several openings at once, and the model fixes every bad ref from one error list.
