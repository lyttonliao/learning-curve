---
title: "A test of an ordering rule needs conflicting inputs"
kind: "concept"
category: "Testing"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "Only `pytest` runs it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev tests only single-match inputs; a reversed scan ships, levels come out wrong for every note with two yes answers, and the notes are re-scored once noticed.", "grade": 2}, "centrality": {"reason": "Opens the section on choosing test cases.", "grade": 2}, "level": {"reason": "Choosing discriminating test inputs is mid-level test design", "grade": 1}}
session_ids: ["7bd7994f-d30f-4140-af32-3f6b48e1c894"]
sources: [{"kind": "transcript", "ref": "7bd7994f-d30f-4140-af32-3f6b48e1c894:L129"}, {"kind": "transcript", "ref": "7bd7994f-d30f-4140-af32-3f6b48e1c894:L158-177"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L79-85"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L193-213"}]
tags: ["testing"]
---

# A test of an ordering rule needs conflicting inputs

## Explanation

`(False, True, True) -> 3` catches a "last yes wins" bug that `(False, True, False) -> 3` misses: with one `yes`, first and last are the same answer, so both implementations agree. A scan from the bottom returns 2 on the two-yes row. Any rule that picks among candidates, by priority, order or precedence, needs a test input where the candidates disagree.

## Why it came up

Quiz on the first-yes-wins test rows.
