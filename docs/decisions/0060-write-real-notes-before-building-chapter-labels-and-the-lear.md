---
number: 60
title: "Write real notes before building chapter labels and the learning path"
date: 2026-12-03
status: "accepted"
source: {kind: "transcript", ref: "4c397b59-1599-4c59-a9a0-25bdc88630ac:L89-145"}
---

# 0060. Write real notes before building chapter labels and the learning path

## Context

About 65 commits in, zero ADRs and notes were written. Step 7 planned `course chapter`, `chapters.json` and `course path`, which are Phase 1 and Phase 2 work, before the Phase 0 exit criterion (notes written through the skill).

## Options considered

- **Build chapter and path tooling first**: Keep step 7's order: chapter labels and the learning path, then the live rerun.
- **Exit criterion first** (chosen): Drift guard, SKILL.md rewrite, live rerun writing real notes; chapter and path tooling only if the written notes show a need.

## Decision

Exit criterion first

## Tradeoffs

Chapter labels wait; sessions are marked done before any label exists, which is fine because the transcript copy stays and labels can be backfilled. No effort goes into a stopgap Phase 1 will replace.
