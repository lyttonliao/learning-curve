---
title: "Collect every input's errors before failing, so one bad file hides nothing"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`code refs`, `code drift` and `notes` (its conflict pre-flight) collect every input's error: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "A missing first file stops the run; the other files' bad refs appear only on later runs; a local fix.", "grade": 1}, "centrality": {"reason": "A detail of reporting errors to the model.", "grade": 1}, "level": {"reason": "Error accumulation versus fail-fast is learned shipping validators and CLIs.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "bbb3993"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L203-229"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L189-192"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L295-304"}, {"kind": "code", "ref": "6c3f50b:learning_curve/notes.py:L48-61"}, {"kind": "code", "ref": "6c3f50b:learning_curve/notes.py:L40-46"}]
tags: ["error-handling"]
---

# Collect every input's errors before failing, so one bad file hides nothing

## Explanation

`code refs` loops over files, appends each file's errors to one list, and on an unreadable file appends a `value_error` naming the file and `continue`s to the next. It fails once at the end with every error. Raising on the first problem (fail-fast) would show one error per run. Accumulate when the caller fixes all errors in one pass; fail fast when a later step needs the earlier one to succeed.

## Why it came up

`code refs` checks several openings at once, and the model fixes every bad ref from one error list.
