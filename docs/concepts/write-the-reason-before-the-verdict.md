---
title: "Write the reason before the verdict"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "`Grade` puts `reason` before `grade` in the payload `notes` validates: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev puts the grade first; grades follow first impressions, and quiz selection ranks the wrong notes until the rubric is re-extracted.", "grade": 2}, "centrality": {"reason": "A chapter on structuring an LLM's judgment is built on it.", "grade": 3}, "level": {"reason": "Reason before verdict because autoregressive output conditions on prior tokens; LLM prompting judgment.", "grade": 2}}
session_ids: ["03bfbabe-f272-4cb9-9092-6cc7411f5dd5"]
sources: [{"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L251"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L348-355"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L106"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L128"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run5-spec.md:L7"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run5-spec.md:L35-36"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run3-spec.md:L25"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L145-150"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L70"}]
tags: ["llm", "structured-output"]
---

# Write the reason before the verdict

## Explanation

A model generates one token at a time, each conditioned on the ones before. With the reason field first, the answer is conditioned on reasoning already written; with the answer first, the model commits on first impression and the reason can only rationalize it. Auditability is why reasons exist, not why they come first. So each rubric `reason` key precedes its `grade`, since the model writes JSON keys in schema order.

## Why it came up

Designing the rubric fields, then a quiz on their order.

## Misconception

Thought the reason comes first for auditability; a reason after its answer is still auditable, and the order matters because generation is autoregressive.
