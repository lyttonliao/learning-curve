---
number: 102
title: "Holistic mode reads all commit messages by area, diffs on demand"
date: 2026-12-22
status: "superseded-by-0103"
source: {kind: "commit", ref: "4a02c0d"}
---

# 0102. Holistic mode reads all commit messages by area, diffs on demand

## Context

Holistic mode reads git history beside the code. On this repo all 252 commit messages with bodies are 36,300 chars, but the diffs of learning_curve/ alone are 261,758, past the 100,000-char digest cap. The founding decisions sit in the oldest commits.

## Options considered

- **Recent window**: Read the last N commits or those since a date, with diffs; cheap, but drops the oldest commits, where the founding decisions are.
- **Full-depth messages by area, diffs on demand**: Read every commit message grouped by area; the model pulls a diff only where a message hints at a reason. One area of a large repo can still pass the cap.
- **Full-depth messages by area, filtered past the cap** (chosen): As above; an area whose messages pass 100,000 chars keeps commits with bodies, reverts, renames, dependency changes and large churn, and drops one-line housekeeping.

## Decision

Full-depth messages by area, filtered past the cap

## Tradeoffs

Past the cap the filter can drop a terse commit that mattered; below it, nothing is filtered, and no new budget number is added.
