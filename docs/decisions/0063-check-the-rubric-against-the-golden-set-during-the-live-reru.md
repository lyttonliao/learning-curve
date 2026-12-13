---
number: 63
title: "Check the rubric against the golden set during the live rerun, with a threshold set in advance"
date: 2026-12-03
status: "accepted"
source: {kind: "transcript", ref: "4c397b59-1599-4c59-a9a0-25bdc88630ac:L239-271"}
---

# 0063. Check the rubric against the golden set during the live rerun, with a threshold set in advance

## Context

Each note costs three rubric answers, never scored against the dev's 16 hand-rated notes, and 2 of 9 live answers contradicted their reasons.

## Options considered

- **Drop the rubric until Phase 2**: Add it back when quiz slots exist.
- **Rubric check in the rerun** (chosen): Extract `986bed3c` twice; keep the rubric if agreement is at least 75% of matched notes and drift is at most 2, else tighten the prompt and rerun once, adding a separate grading call only if it still fails.

## Decision

Rubric check in the rerun

## Tradeoffs

No code and no eval script; the comparison is by hand on 16 items. Writing the threshold down first stops a borderline result being argued into a pass.
