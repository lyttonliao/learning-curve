---
title: "Break the code on purpose to prove a test guards it"
kind: "concept"
category: "Testing"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "A practice of the test suite: `pytest`, 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev trusts a green suite; the swapped `except` ships and a user's dropped-section update crashes with a traceback, fixed once someone hits it.", "grade": 2}, "centrality": {"reason": "A chapter on reviewing AI-written tests is built on it: does this test fail when the code is wrong?", "grade": 3}, "level": {"reason": "Watching a test fail for the targeted bug (mutation check) is a mid-level testing habit.", "grade": 1}}
session_ids: ["f7710491-3143-44c8-b144-6ad569bbbbbd"]
sources: [{"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L267"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L325-360"}, {"kind": "code", "ref": "6c3f50b:tests/test_notes.py:L44-49"}, {"kind": "code", "ref": "6c3f50b:tests/test_notes.py:L126-134"}]
tags: ["testing", "mutation-testing"]
---

# Break the code on purpose to prove a test guards it

## Explanation

A green test proves nothing until you see it fail for the bug it targets. A mutation check reverts the fix (remove `context=`, put back the narrow `except OSError`) and confirms the test turns red, then restores it. In `notes`, swapped `except` clauses passed all 129 tests: no test drove a `ValueError` through the CLI, so an update dropping a section crashed instead of returning `note_conflict`.

## Why it came up

Confirming the context test guards `context=`, then a swapped `except` that the whole suite missed.
