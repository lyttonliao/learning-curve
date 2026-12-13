---
number: 37
title: "Keep learning signals separate from importance"
date: 2026-11-27
status: "accepted"
source: {kind: "transcript", ref: "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L225-230"}
---

# 0037. Keep learning signals separate from importance

## Context

Summing learning signals (corrected, rejected alternative, recurred) into importance scored the app's core technique 1, because the dev never got it wrong.

## Options considered

- **Sum into one score**: Signals and topic weight add up to importance.
- **Separate fields** (chosen): Importance measures what you need to know; signals record where you were weak; quiz priority combines both in code.

## Decision

Separate fields

## Tradeoffs

Two fields instead of one; a note the dev struggled with but that matters little is still visible without outranking a core note.
