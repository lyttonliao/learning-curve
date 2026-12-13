---
number: 80
title: "Commit the golden set under evals/"
date: 2026-12-06
status: "accepted"
source: {kind: "transcript", ref: "6a9fdc9c-0206-4024-852f-2d06e022e086:L877-880"}
---

# 0080. Commit the golden set under evals/

## Context

The golden set lived in `.course/staged/`, which is gitignored and can be wiped.

## Options considered

- **Keep it in .course/staged/**: No eval data in the repo.
- **Commit a copy to evals/** (chosen): Golden set and hold-out reference grades are versioned.

## Decision

Commit a copy to evals/

## Tradeoffs

Eval data lives in the repo and goes stale when the rubric shape changes.
