---
title: "An operational definition makes two graders agree"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Context only: the anchors live in the skill prompt, not an entry point.", "grade": 0}, "gap_cost": {"reason": "Dev leaves the counting unit to the grader; rankings depend on which model graded, and every note is regraded once agreement is measured.", "grade": 2}, "centrality": {"reason": "Opens the section on writing anchors graders can apply.", "grade": 2}, "level": {"reason": "Operational definitions to raise inter-rater agreement are evaluation methodology.", "grade": 2}}
session_ids: ["6a9fdc9c-0206-4024-852f-2d06e022e086", "962fc379-f047-46cc-9274-c97f33685019"]
sources: [{"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L1172-1182"}, {"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L1333"}, {"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L124"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L125"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L128"}, {"kind": "commit", "ref": "c9d53bf"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0081-usage-grades-the-share-of-entry-points-that-run-through-a-co.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0081-usage-grades-the-share-of-entry-points-that-run-through-a-co.md:L19"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run3-spec.md:L19-21"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L3-7"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run3-spec.md:L29"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L81"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L83"}]
tags: ["rubric", "inter-rater"]
---

# An operational definition makes two graders agree

## Explanation

Graders with the same facts disagreed because each picked its own counting unit: one counted `include_context=False` as one branch, another as three CLIs. An operational definition swaps a judgment for a test a grader can apply: `usage` became the share of entry points a concept runs through, and `gap_cost` reasons name the failure scenario before the grade, so a split shows as a different scenario. In run 3, `usage` agreement rose from 10 to 19 of 21 and pairwise order agreement to 89%.

## Why it came up

Diagnosing why graders with the same facts gave different grades; later, the prerequisite test for leverage.
