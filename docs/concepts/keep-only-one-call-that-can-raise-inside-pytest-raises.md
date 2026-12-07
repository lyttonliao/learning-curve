---
title: "Keep only one call that can raise inside `pytest.raises`"
kind: "concept"
category: "Testing"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "Only `pytest` runs it: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "A setup helper raises the expected error and the test passes without testing the code; a broken check ships unnoticed.", "grade": 2}, "centrality": {"reason": "A detail inside asserting the right failure.", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L308-315"}]
tags: ["pytest"]
---

# Keep only one call that can raise inside `pytest.raises`

## Explanation

SonarQube S5778: the block held `make_session(...)` and `session_end(...)`. If the helper raised a `ValueError` itself, the test would pass without reaching the code under test. Build the payload before the `with`, so only the call under test is inside. Parametrize stays: it is about cases, not about the block.

## Why it came up

A SonarQube warning on the bad-session-id test.

## Misconception

Thought S5778 conflicted with parametrizing several cases; it is about how many calls sit inside the `pytest.raises` block.
