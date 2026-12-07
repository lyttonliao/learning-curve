---
number: 15
title: "The SessionEnd hook fails open"
date: 2026-11-24
status: "accepted"
source: {kind: "transcript", ref: "c683d3df-d28b-44ba-8e33-93fbc8982722:L189"}
---

# 0015. The SessionEnd hook fails open

## Context

A crashing or hanging hook could disturb session exit.

## Options considered

- **Fail open** (chosen): `session-end` catches every exception, reports to stderr and exits 0.
- **Fail loudly**: Let errors propagate like `init`, `queue` and `done`.

## Decision

Fail open

## Tradeoffs

Missing one capture is cheaper than breaking the workflow, but failures are invisible unless logged.
