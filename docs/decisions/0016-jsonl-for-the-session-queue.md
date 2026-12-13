---
number: 16
title: "JSONL for the session queue"
date: 2026-11-24
status: "accepted"
source: {kind: "transcript", ref: "c683d3df-d28b-44ba-8e33-93fbc8982722:L377"}
---

# 0016. JSONL for the session queue

## Context

The queue gets one entry per ended session.

## Options considered

- **JSONL** (chosen): Append one line per session; no read-modify-write.
- **One JSON array**: Read, modify and rewrite the whole file per session.

## Decision

JSONL

## Tradeoffs

Append-only lines cannot corrupt each other when two sessions end at once; rewrites (`done`) are still needed to drain.
