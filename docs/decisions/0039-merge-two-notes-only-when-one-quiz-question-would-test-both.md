---
number: 39
title: "Merge two notes only when one quiz question would test both"
date: 2026-11-27
status: "accepted"
source: {kind: "transcript", ref: "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L172-188"}
---

# 0039. Merge two notes only when one quiz question would test both

## Context

The spike produced near-duplicates: three notes on Pydantic validators and two on regex dispatch.

## Options considered

- **Merge near-duplicates**: Combine notes on the same topic.
- **One-question rule** (chosen): Merge only when a single quiz question would test both; otherwise keep them apart.

## Decision

One-question rule

## Tradeoffs

The `fullmatch` note merges into the dispatch-table note; the three validator notes stay separate, so some topics keep several notes.
