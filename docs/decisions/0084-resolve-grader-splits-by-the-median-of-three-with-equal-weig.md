---
number: 84
title: "Resolve grader splits by the median of three, with equal weight"
date: 2026-12-07
status: "accepted"
source: {kind: "transcript", ref: "962fc379-f047-46cc-9274-c97f33685019:L1338-1343"}
---

# 0084. Resolve grader splits by the median of three, with equal weight

## Context

Run 4 had three centrality grades per note: the main session's (not blind), Opus and Sonnet.

## Options considered

- **Weight the main session**: Its grades break ties.
- **Weight the stronger model**: Opus counts more.
- **Mean of three**: Average the grades.
- **Median of three** (chosen): Every grader counts equally.

## Decision

Median of three

## Tradeoffs

No grader earns more weight until one is scored against the dev's own labels.
