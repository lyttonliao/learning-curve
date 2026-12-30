---
title: "A readiness threshold should count only important notes"
kind: "tradeoff"
category: "Pipeline design"
part: "project"
importance: 2
rubric: {"usage": {"reason": "Context only: no entry point computes readiness yet.", "grade": 0}, "gap_cost": {"reason": "Quizzes fire on trivia before real material exists; changing the threshold and rerunning fixes it.", "grade": 2}, "centrality": {"reason": "A detail of the quiz trigger.", "grade": 1}, "level": {"reason": "A threshold should count only the items that matter, else filler trips it; product logic.", "grade": 1}}
session_ids: ["562f8231-d95b-4653-aad7-25d755f162a8"]
sources: [{"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L206"}, {"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L226"}, {"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L279-298"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L139"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0073-quiz-readiness-is-a-code-threshold-announced-at-sessionstart.md:L18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0073-quiz-readiness-is-a-code-threshold-announced-at-sessionstart.md:L26"}]
tags: ["quizzes"]
---

# A readiness threshold should count only important notes

## Explanation

A category is quiz-ready once it holds N unquizzed notes at or above an importance threshold. Counting every note lets low-level details fill the count: session 2's 2 core notes plus 3 trivia notes would reach 5 and fire a quiz too early. Notes follow content, not turns: one long debug can give 3 notes, a short design talk 15. The breakpoint N stays an open question, measured after real batches.

## Why it came up

The dev asked whether tiny details would inflate a note-count threshold.

## Misconception

Thought the note count follows the number of turns in a session; it follows content.
