---
number: 98
title: "Every CLI main returns an exit code, course included"
date: 2026-12-20
status: "accepted"
source: {kind: "commit", ref: "ad5859f"}
---

# 0098. Every CLI main returns an exit code, course included

## Context

ADR 0021 had `course.main` return None because it always returned 0. `course` and `transcript` then let failures raise as tracebacks, while every other CLI returns an int and prints {"errors": [...]} on failure.

## Options considered

- **Return int** (chosen): Same contract as the other CLIs: failures print JSON errors and exit non-zero; session-end stays fail-open and returns 0.
- **Return None**: Keep ADR 0021: no return value, failures surface as tracebacks.

## Decision

Return int

## Tradeoffs

`fail` and `Errors` move to a leaf module, `learning_curve.errors`, to break the import cycle: `cli` imports `course` and `transcript`, which now need `fail`.
