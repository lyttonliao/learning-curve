---
number: 23
title: "Cap each digest entry at 2,000 characters, keeping the head"
date: 2026-11-25
status: "superseded-by-0029"
source: {kind: "transcript", ref: "a58a1084-601e-4cd9-8979-d86f425c460e:L149-159"}
upgrade_trigger: "Extraction misses decisions stated at the end of a long message (switch to head+tail), or a digest exceeds one context (split into passes)."
---

# 0023. Cap each digest entry at 2,000 characters, keeping the head

## Context

One session's digest was 82k characters (about 20k tokens), with a single 16k entry making 20% of it.

## Options considered

- **Per-entry cap** (chosen): Clip each entry to 2,000 characters with a `[...cut N chars]` marker; drops pasted dumps and code bodies.
- **Whole-digest cap**: Needs a rule for what to drop first; wait for about 5 sessions of data.

## Decision

Per-entry cap

## Tradeoffs

Saved 26% on the measured session; a long rationale gets clipped, and head-only clipping loses a conclusion stated at the end.

## Upgrade trigger

Extraction misses decisions stated at the end of a long message (switch to head+tail), or a digest exceeds one context (split into passes).
