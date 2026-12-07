---
number: 14
title: "Copy the transcript instead of storing its path"
date: 2026-11-24
status: "accepted"
source: {kind: "transcript", ref: "c683d3df-d28b-44ba-8e33-93fbc8982722:L377"}
---

# 0014. Copy the transcript instead of storing its path

## Context

Extraction is deferred, and Claude Code deletes old transcripts (`cleanupPeriodDays`, default 30).

## Options considered

- **Copy** (chosen): `session_end` copies the transcript into `.course/transcripts/`.
- **Store the path**: Queue only the transcript's path.

## Decision

Copy

## Tradeoffs

Disk space for a copy, in exchange for a transcript that still exists at review time.
