---
number: 20
title: "Re-queue a resumed session after it was drained"
date: 2026-11-24
status: "accepted"
source: {kind: "transcript", ref: "c683d3df-d28b-44ba-8e33-93fbc8982722:L174-189"}
---

# 0020. Re-queue a resumed session after it was drained

## Context

A session queued, drained with `done`, then resumed is queued again.

## Options considered

- **Re-extract** (chosen): Treat it as a new queue entry and extract it again.
- **Skip**: Never re-queue a drained session.

## Decision

Re-extract

## Tradeoffs

The user may be asked again about decisions already confirmed; dedupe by `source.ref` can come later.
