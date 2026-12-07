---
number: 13
title: "Queue sessions at session end; extract later"
date: 2026-11-24
status: "accepted"
source: {kind: "transcript", ref: "c683d3df-d28b-44ba-8e33-93fbc8982722:L377"}
---

# 0013. Queue sessions at session end; extract later

## Context

Decisions made in chat vanish when Claude Code deletes old transcripts; something must capture each session.

## Options considered

- **Queue and defer** (chosen): The hook copies the transcript and queues it; extraction runs later in one pass the user starts.
- **Extract in the hook**: Run an LLM call (`claude -p`) from the hook on every session end.

## Decision

Queue and defer

## Tradeoffs

No silent token spend and several sessions per pass, at the cost of reviewing later when memory is fainter.
