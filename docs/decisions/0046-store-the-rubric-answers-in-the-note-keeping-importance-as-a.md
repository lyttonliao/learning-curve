---
number: 46
title: "Store the rubric answers in the note, keeping importance as a copy"
date: 2026-11-29
status: "accepted"
source: {kind: "transcript", ref: "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L331-362"}
---

# 0046. Store the rubric answers in the note, keeping importance as a copy

## Context

Notes stored only the computed `importance`, so reordering the levels would need re-extracting every session, and the reasons were lost.

## Options considered

- **Importance only**: Write the computed level alone.
- **Rubric plus importance** (chosen): Write the rubric as one JSON line; keep `importance` as a readable copy.
- **Rubric only**: Drop `importance` from the file.

## Decision

Rubric plus importance

## Tradeoffs

Levels can be recomputed with no LLM call and each reason stays auditable; `importance:` in the file goes stale after an order change, so code must recompute it from `rubric`.
