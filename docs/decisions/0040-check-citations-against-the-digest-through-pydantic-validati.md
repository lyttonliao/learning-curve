---
number: 40
title: "Check citations against the digest through Pydantic validation context"
date: 2026-11-27
status: "accepted"
source: {kind: "transcript", ref: "9d1f23e0-66b4-4381-b83c-1a23d1541030:L82-105"}
---

# 0040. Check citations against the digest through Pydantic validation context

## Context

A cited `L<n>` must be an entry marker in its session's digest, but `Concept.model_validate` sees only the note.

## Options considered

- **Validation context** (chosen): Pass `context={"markers": {session: set[int]}}`; a model validator reads `info.context`.
- **Separate CLI check**: Check refs in the notes CLI after validation; keeps the model pure.

## Decision

Validation context

## Tradeoffs

The error takes the same `ValidationError` to JSON to retry path as every other check, but the model depends on outside state and the check silently skips when no context is passed.
