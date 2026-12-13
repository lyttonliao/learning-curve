---
number: 58
title: "`validate` and `adr` reject a transcript ref without `--session`"
date: 2026-12-02
status: "accepted"
source: {kind: "transcript", ref: "e695e8d2-658f-462a-aa15-2109d7e5a255:L83"}
---

# 0058. `validate` and `adr` reject a transcript ref without `--session`

## Context

`validate` and `adr` never passed a validation context, so a Decision's transcript ref was never checked against the digest's entry markers. The marker check skips when there is no context.

## Options considered

- **Skip without `--session`**: Check refs when `--session` is given, otherwise accept them unchecked.
- **Fail without `--session`** (chosen): A transcript ref with no `--session` is a `session_missing` error; `pr` and `commit` refs need none.

## Decision

Fail without `--session`

## Tradeoffs

Every caller citing a transcript must pass `--session`, and existing tests needed a seeded transcript. Skipping silently is how the gap stayed hidden.
