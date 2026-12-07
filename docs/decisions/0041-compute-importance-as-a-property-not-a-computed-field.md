---
number: 41
title: "Compute importance as a property, not a computed field"
date: 2026-11-28
status: "accepted"
source: {kind: "transcript", ref: "7bd7994f-d30f-4140-af32-3f6b48e1c894:L101"}
---

# 0041. Compute importance as a property, not a computed field

## Context

Importance became a level computed from the rubric answers; `render_concept` reads `concept.importance`, and `Concept` uses `extra="forbid"`.

## Options considered

- **@computed_field**: Pydantic includes the value in `model_dump()` output.
- **@property** (chosen): A plain attribute, left out of dumps.

## Decision

@property

## Tradeoffs

A dump validates back and the round-trip test holds; JSON output lacks the level until something needs it, then switch to `@computed_field`.
