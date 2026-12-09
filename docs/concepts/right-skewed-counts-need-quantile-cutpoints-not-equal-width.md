---
title: "Right-skewed counts need quantile cutpoints, not equal-width ranges"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 1
rubric: {"usage": {"reason": "Context only: the bucketing code was removed.", "grade": 0}, "gap_cost": {"reason": "Most notes land in one bucket, seen in the first distribution; refit the cutpoints.", "grade": 1}, "centrality": {"reason": "A detail of turning counts into grades.", "grade": 1}, "level": {"reason": "Quantile cutpoints for skewed distributions in bucketing scores; data-analysis judgment.", "grade": 2}}
session_ids: ["962fc379-f047-46cc-9274-c97f33685019"]
sources: [{"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L222-274"}, {"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L393-405"}]
tags: ["statistics", "binning"]
---

# Right-skewed counts need quantile cutpoints, not equal-width ranges

## Explanation

Counts such as dependents per note are right-skewed: most notes have 0-3, and a long tail runs to 10. Equal-width ranges (1-3, 4-6, 7+) put 108 of 200 simulated notes at grade 1. Quantile cutpoints follow the data: narrow buckets where notes are dense (0, 1, 2-3) and one wide bucket for the tail (4+), so each grade gets about a quarter. Ties keep the groups from being exact quarters, and the cutpoints are refit if the counts change.

## Why it came up

The dev proposed fixed count ranges for leverage, then a quiz on why they cluster.

## Misconception

Thought the fixed ranges create the skew; the skew is in the counts, and equal-width ranges ignore its shape.
