---
number: 47
title: "No per-session note cap until extraction is measured"
date: 2026-11-29
status: "provisional"
source: {kind: "transcript", ref: "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L437-452"}
upgrade_trigger: "Unrestrained extraction has run on 4-5 sessions of different kinds."
---

# 0047. No per-session note cap until extraction is measured

## Context

One 31k-character session produced 17 notes, against a planned cap of 15.

## Options considered

- **Fixed cap of 30**: `Field(max_length=30)` on the notes payload as a runaway guard.
- **Scaling cap**: About one note per 2,000 digest characters, passed in as validation context.
- **Measure first** (chosen): Ship the notes CLI uncapped; set a loose ceiling after unrestrained runs on several kinds of session.

## Decision

Measure first

## Tradeoffs

No guard against the LLM dumping trivia until the live test; how many notes a session yields depends on its content, not its length.

## Upgrade trigger

Unrestrained extraction has run on 4-5 sessions of different kinds.
