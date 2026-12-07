---
number: 38
title: "A correction counts only when the developer was wrong"
date: 2026-11-27
status: "accepted"
source: {kind: "transcript", ref: "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L163-185"}
---

# 0038. A correction counts only when the developer was wrong

## Context

One spike note scored as "the developer was corrected" because the assistant had corrected itself.

## Options considered

- **Any correction**: Count every correction in the session.
- **Developer's own mistakes** (chosen): Count a correction only when the developer stated something wrong.

## Decision

Developer's own mistakes

## Tradeoffs

Fewer misconception notes; the assistant's self-corrections and the dev's incomplete answers no longer count as the dev being wrong.
