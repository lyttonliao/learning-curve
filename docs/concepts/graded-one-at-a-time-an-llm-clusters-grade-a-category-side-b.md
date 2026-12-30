---
title: "Graded one at a time, an LLM clusters; grade a category side by side"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Context only: the grading pass lives in the skill prompt.", "grade": 0}, "gap_cost": {"reason": "Most notes land on one grade, which then ranks nothing; quiz selection becomes noise and the batch is regraded.", "grade": 2}, "centrality": {"reason": "Opens the section on spreading grades.", "grade": 2}, "level": {"reason": "LLM grader ceiling effects and central tendency, fixed by side-by-side grading, are evaluation methodology.", "grade": 2}}
session_ids: ["962fc379-f047-46cc-9274-c97f33685019"]
sources: [{"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L124-157"}, {"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L794"}, {"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L1038-1046"}, {"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L1381"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L127"}, {"kind": "commit", "ref": "e6effbc"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0083-centrality-replaces-leverage-judged-per-category-with-a-cap.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0083-centrality-replaces-leverage-judged-per-category-with-a-cap.md:L19"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run5-spec.md:L20"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run5-spec.md:L33"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L9"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run3-opus.txt:L1-21"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L84"}]
tags: ["rubric", "ceiling-effect"]
---

# Graded one at a time, an LLM clusters; grade a category side by side

## Explanation

In run 3 every note got `leverage` 2 or 3, a ceiling effect: a grade nearly every item reaches cannot rank them. Counting strict dependents moved the pile to 2 (41 of 60 notes), because the extractor listed 2-3 by habit. Models drift to the middle grade when grading one note at a time. Ranking a whole category side by side, with at most two 3s, forces spread by construction, like curving an exam. Run 4 gave centrality 5/23/18/9 across grades 0-3.

## Why it came up

`leverage` saturated in run 3 and clustered again in live batch 1.
