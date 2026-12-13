---
title: "Score a prompt on a held-out set it was never tuned on"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Context only: the check runs by hand outside the 9 entry points.", "grade": 0}, "gap_cost": {"reason": "Dev tunes the rubric on the golden session and trusts its score; grades ship miscalibrated to every note and are re-extracted once quizzes expose them.", "grade": 2}, "centrality": {"reason": "Opens the section on testing a grader honestly.", "grade": 2}, "level": {"reason": "Score on a held-out set to avoid train/test contamination; evaluation methodology.", "grade": 3}}
session_ids: ["0533bd23-2473-4388-a5bd-83fa056cc10c"]
sources: [{"kind": "transcript", "ref": "0533bd23-2473-4388-a5bd-83fa056cc10c:L184"}, {"kind": "transcript", "ref": "0533bd23-2473-4388-a5bd-83fa056cc10c:L327"}, {"kind": "transcript", "ref": "0533bd23-2473-4388-a5bd-83fa056cc10c:L354"}, {"kind": "transcript", "ref": "0533bd23-2473-4388-a5bd-83fa056cc10c:L442"}]
tags: ["evals", "leakage"]
---

# Score a prompt on a held-out set it was never tuned on

## Explanation

Tuning the rubric on `986bed3c`'s misses, then scoring it on `986bed3c`, flatters the score: train/test contamination. SKILL.md's rubric table also used 4 golden notes as examples, so those are left out of scoring. An honest number needs a held-out session rated blind, with none of its notes used as prompt examples. Picking a new test session because the first scored badly is cherry-picking: the test then depends on the result.

## Why it came up

Reviewing why 71% flatters the tightened rubric, then the dev asking to swap the hold-out after it scored 30%.

## Misconception

Thought the 4 example notes were themselves contaminated; they are fine, but they inflate the score because the extractor gets them right by copying.
