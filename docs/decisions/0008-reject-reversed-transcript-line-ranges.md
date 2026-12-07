---
number: 8
title: "Reject reversed transcript line ranges"
date: 2026-11-22
status: "accepted"
source: {kind: "transcript", ref: "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L167-175"}
---

# 0008. Reject reversed transcript line ranges

## Context

The ref regex checks format only, so `abc:L30-12` passes though it points at nothing; Claude writes refs and can swap the numbers.

## Options considered

- **Reject** (chosen): A validator compares the two captured line numbers and fails when end < start.
- **Handle programmatically**: Accept the ref and normalize the range in code.

## Decision

Reject

## Tradeoffs

One more rule and test, in exchange for catching an LLM slip before it reaches an ADR on disk.
