---
title: "Greedy `.*` versus lazy `.*?`, and `re.DOTALL`"
kind: "concept"
category: "Regular expressions"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`transcript` strips reminders with it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev writes greedy `.*`; the digest silently loses the dev's text between two reminders, caught only by a test with two blocks.", "grade": 2}, "centrality": {"reason": "Opens the section on quantifiers.", "grade": 2}, "level": {"reason": "Greedy vs lazy quantifiers and DOTALL are mid-level regex.", "grade": 1}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L292"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L294-305"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L15"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L62"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L71-80"}, {"kind": "commit", "ref": "0f8b040"}]
tags: ["regex"]
---

# Greedy `.*` versus lazy `.*?`, and `re.DOTALL`

## Explanation

With two `<system-reminder>` blocks and text B between them, greedy `.*` runs from the first opening tag to the last closing tag and deletes B; lazy `.*?` stops at the first closing tag and keeps it. `*` already allows zero characters, so an empty block matches either way. By default `.` does not match a newline, so a multi-line block is left in place unless the pattern uses `re.DOTALL`.

## Why it came up

Stripping inline reminder tags from the digest.

## Misconception

Thought greedy `.*` needed something to match, so an empty reminder would fail; `*` allows zero characters, and the difference is how far the match runs.
