---
number: 56
title: "Finish one session before extracting the next"
date: 2026-12-01
status: "superseded-by-0064"
source: {kind: "transcript", ref: "9b32ddf7-040f-498f-b40c-713ee06a51dd:L286"}
---

# 0056. Finish one session before extracting the next

## Context

The skill digested every queued session up front, so session B's extraction never saw a note session A was about to write and proposed a duplicate instead of `updates`.

## Options considered

- **All digests up front**: Digest and extract every session, then review and write.
- **One session at a time** (chosen): Extract, check, review, write and mark done one session before the next, re-listing slugs each time.

## Decision

One session at a time

## Tradeoffs

One review per session instead of one per batch; each extraction sees the notes the earlier sessions wrote.
