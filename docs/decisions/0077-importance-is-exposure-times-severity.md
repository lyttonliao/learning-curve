---
number: 77
title: "Importance is exposure times severity"
date: 2026-12-06
status: "accepted"
source: {kind: "transcript", ref: "6a9fdc9c-0206-4024-852f-2d06e022e086:L802-840"}
---

# 0077. Importance is exposure times severity

## Context

The three grades need one score. A plain sum was recorded first; the dev's ranking rule then weighed `gap_cost` more, without a reason for any weight.

## Options considered

- **Plain sum**: Compensatory: each grade adds weight on its own.
- **Gap cost first or doubled**: Lexicographic, or `gap_cost` counted twice.
- **Exposure times severity** (chosen): (`usage` + `leverage`) x `gap_cost`, 0-18.
- **Add detectability**: A fourth factor for how silent a failure is.

## Decision

Exposure times severity

## Tradeoffs

A note with `gap_cost` 0 scores 0, and `usage` 0 still needs an explicit filter when the other exposure grade is above 0.
