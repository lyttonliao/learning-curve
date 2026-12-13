---
number: 48
title: "`load` raises `PayloadError` instead of returning the value or its errors"
date: 2026-11-29
status: "accepted"
source: {kind: "transcript", ref: "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L492"}
---

# 0048. `load` raises `PayloadError` instead of returning the value or its errors

## Context

The notes CLI needs the loader to validate `list[Concept]`; callers told success from errors with `isinstance(result, Decision)`.

## Options considered

- **Return T | Errors**: Keep returning the errors list on failure.
- **Raise PayloadError** (chosen): Return the validated value; raise an exception carrying the errors.

## Decision

Raise PayloadError

## Tradeoffs

A `list[Concept]` result is a list just like `Errors`, so `isinstance` cannot tell them apart; callers now need a `try`.
