---
title: "Give each graded dimension one scale; harm types become examples"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Context only: the anchors live in the skill prompt.", "grade": 0}, "gap_cost": {"reason": "Graders split on the same note because each picks a different criterion; rankings depend on the model, and notes are regraded once measured.", "grade": 2}, "centrality": {"reason": "Opens the section on writing anchors.", "grade": 2}, "level": {"reason": "Giving each rubric dimension one scale to reduce grader disagreement is evaluation methodology.", "grade": 2}}
session_ids: ["6a9fdc9c-0206-4024-852f-2d06e022e086"]
sources: [{"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L1020-1038"}, {"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L1159"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L126"}, {"kind": "commit", "ref": "1c62d69"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0076-importance-becomes-three-graded-dimensions-not-a-first-yes-l.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0078-gap-cost-grades-recovery-cost-with-harm-types-as-examples.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0078-gap-cost-grades-recovery-cost-with-harm-types-as-examples.md:L20"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run3-spec.md:L22"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L3-6"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run5-spec.md:L18"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L75"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L82"}]
tags: ["rubric", "anchors"]
---

# Give each graded dimension one scale; harm types become examples

## Explanation

Graders split on `gap_cost` because the anchor mixed two criteria: "3 = correctness" made a `json.dumps` crash on a date a 3, yet it shows on first run and takes one line to fix. A grader facing two criteria picks one. Recovery cost became the one scale: the later a gap is found, the more it costs (the cost-of-change curve). Harm types became examples. A model shape that cannot meet its requirements never throws, yet grades 3. Agreement rose from 11 to 19 of 21.

## Why it came up

Blind Opus and Sonnet graders split on `gap_cost`; the dev objected that design gaps never fail loudly.
