---
number: 83
title: "Centrality replaces leverage, judged per category with a cap"
date: 2026-12-07
status: "accepted"
source: {kind: "transcript", ref: "962fc379-f047-46cc-9274-c97f33685019:L1009-1049"}
---

# 0083. Centrality replaces leverage, judged per category with a cap

## Context

Counting strict dependents clustered `leverage` at 2 (41 of 60 notes in batch 1). The dev wants grading like a textbook author's: some concepts matter more to teach, even when used rarely.

## Options considered

- **Count strict dependents**: Code buckets the count into 0-3; it clustered at 2.
- **Drop leverage**: `usage` x `gap_cost`; 92% same order, but rarely used chapter cores sink.
- **Centrality per category** (chosen): The model grades how much an engineer needs it to direct, review and debug AI code, a category side by side, at most two 3s.

## Decision

Centrality per category

## Tradeoffs

A judgment grade needs blind graders to check it, the cap lives only in the prompt, and the rename migrated 55 notes.
