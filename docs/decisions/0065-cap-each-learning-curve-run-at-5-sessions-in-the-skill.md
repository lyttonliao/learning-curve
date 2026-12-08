---
number: 65
title: "Cap each `/learning-curve` run at 5 sessions, in the skill"
date: 2026-12-04
status: "accepted"
source: {kind: "transcript", ref: "4c397b59-1599-4c59-a9a0-25bdc88630ac:L391-435"}
---

# 0065. Cap each `/learning-curve` run at 5 sessions, in the skill

## Context

14 queued sessions held about 430k characters of digest, likely forcing a compaction mid-run that would lose which categories were already used.

## Options considered

- **All sessions in one run**: Extract the whole queue in one context.
- **5 per run in the skill** (chosen): SKILL.md takes the first 5 queued sessions and reports how many remain.
- **`--limit` flag on `course queue`**: Enforce the cap in the CLI.

## Decision

5 per run in the skill

## Tradeoffs

Several runs to drain a long queue. Each batch fits one context; later batches read categories back from notes on disk. The model can count to 5, so no CLI flag.
