---
title: "A config error should name the file and the command that fixes it"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`course list`, `course check`, `course uncheck` read the files: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "A bad config prints a bare traceback; the user reads code to learn which file broke, then fixes it.", "grade": 1}, "centrality": {"reason": "A detail inside the section on CLI error output.", "grade": 1}, "level": {"reason": "Actionable error messages are learned shipping features.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L45-56"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L70-80"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L216-238"}, {"kind": "commit", "ref": "320933d"}, {"kind": "commit", "ref": "4582272"}]
tags: ["errors"]
---

# A config error should name the file and the command that fixes it

## Explanation

A malformed `config.json` used to surface as a bare `KeyError`, `JSONDecodeError` or `TypeError`, which names neither the file nor the fix. `outline` now catches bad JSON, a missing key and a non-object top level and raises one `ValueError`: `<path> has no valid level; run course init --level beginner|mid|senior|staff`. A malformed `selection.json` likewise says to fix it or delete it to drop every pick. The user fixes it in one step without reading code.

## Why it came up

Two fixes replaced bare exceptions from `config.json` and `selection.json` with a `ValueError` naming the file and the fix.
