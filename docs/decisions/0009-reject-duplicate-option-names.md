---
number: 9
title: "Reject duplicate option names"
date: 2026-11-22
status: "accepted"
source: {kind: "transcript", ref: "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L167-175"}
---

# 0009. Reject duplicate option names

## Context

Claude writes `options_considered` and may list one option twice; `chosen` then matches two entries and the ADR overstates what was weighed.

## Options considered

- **Reject** (chosen): A model validator fails when two options share a name (exact, case-sensitive like `chosen`).
- **Allow**: The spec does not forbid it; `chosen` still passes rule 5.

## Decision

Reject

## Tradeoffs

One more rule and test, in exchange for an unambiguous `chosen`.
