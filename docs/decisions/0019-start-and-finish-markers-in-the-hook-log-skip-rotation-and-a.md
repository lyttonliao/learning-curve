---
number: 19
title: "Start and finish markers in the hook log; skip rotation and a fallback log"
date: 2026-11-24
status: "accepted"
source: {kind: "transcript", ref: "c683d3df-d28b-44ba-8e33-93fbc8982722:L602-622"}
---

# 0019. Start and finish markers in the hook log; skip rotation and a fallback log

## Context

Remaining gaps: a timeout kill leaves no line, `$HOME` may be unwritable, one shared log has no rotation.

## Options considered

- **Start and finish markers** (chosen): A `started` line without `finished` means the hook was killed; also tells never-ran from not-opted-in.
- **Fallback log in /tmp**: Covers unwritable `$HOME`, a case where the machine is already broken.
- **Log rotation**: Caps size; about 2 MB per 10,000 sessions.

## Decision

Start and finish markers

## Tradeoffs

Two log lines per good run instead of silence; unwritable `$HOME` and rotation stay known gaps.
