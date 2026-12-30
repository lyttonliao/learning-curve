---
title: "Cohen's kappa corrects agreement for chance"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Context only: the kappa eval is planned and no entry point runs it, 0 of 17.", "grade": 0}, "gap_cost": {"reason": "The dev gates strict mode on raw agreement; with skewed pass/fail labels a near-chance grader looks reliable and blocks users wrongly until the gate is changed.", "grade": 2}, "centrality": {"reason": "Opens the inter-rater agreement section of evaluating LLM output.", "grade": 2}, "level": {"reason": "Chance-corrected agreement is evaluation methodology learned owning a system that grades.", "grade": 2}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:DESIGN.md:L179"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L191"}, {"kind": "doc", "ref": "https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html#sklearn.metrics.cohen_kappa_score", "accessed": "2026-12-23"}]
tags: ["evals", "statistics"]
---

# Cohen's kappa corrects agreement for chance

## Explanation

Raw agreement counts how often two graders give the same label; some of that happens by chance. Cohen's kappa is (p_o - p_e) / (1 - p_e): p_o is the observed agreement, p_e the agreement expected if both assigned labels at random, estimated from each grader's own label frequencies. It runs from -1 to 1; 0 means no agreement beyond chance. The design treats kappa below about 0.6 on about 30 hand-graded answers as too low to trust the strict quiz gate.

## Why it came up

The planned grader-agreement eval gates strict mode on kappa, not raw agreement.
