---
title: "Inside brackets a hyphen makes a range unless it comes last"
kind: "concept"
category: "Regular expressions"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "The ref patterns run in `validate`, `adr`, `notes`, `code refs`, `code drift` and `course list` (through `read_front`): 6 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev writes `a-F`; the module fails to import with `re.PatternError` on the first run, fixed in one character.", "grade": 1}, "centrality": {"reason": "A detail inside the section on regex syntax.", "grade": 1}, "level": {"reason": "Character-class hyphen ranges are a regex gotcha.", "grade": 1}}
session_ids: ["9b32ddf7-040f-498f-b40c-713ee06a51dd"]
sources: [{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L324-365"}, {"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L412"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L18"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L122"}, {"kind": "code", "ref": "6c3f50b:learning_curve/text.py:L6"}]
tags: ["regex"]
---

# Inside brackets a hyphen makes a range unless it comes last

## Explanation

`[...]` matches one character from a set; `\w` is a letter, digit or `_`, `\d` a digit. `[\w-]+` is a run of those plus `-`, the shape of a session id: `${CLAUDE_SESSION_ID}:L1` fails at `$`, but a bare `CLAUDE_SESSION_ID:L1` passes. A hyphen between two characters is a range that must run upward by code point: `[0-9a-fa-F]` raises `re.PatternError: bad character range a-F` (97 to 70).

## Why it came up

Quiz on whether an unsubstituted `${CLAUDE_SESSION_ID}` passes the ref pattern, then a typo in the SHA pattern.
