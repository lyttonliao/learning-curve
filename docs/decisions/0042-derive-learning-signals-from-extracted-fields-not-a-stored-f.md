---
number: 42
title: "Derive learning signals from extracted fields, not a stored field"
date: 2026-11-28
status: "accepted"
source: {kind: "transcript", ref: "7bd7994f-d30f-4140-af32-3f6b48e1c894:L195-205"}
---

# 0042. Derive learning signals from extracted fields, not a stored field

## Context

Each signal (corrected, alternative, recurred) already has a source field on `Concept`: `misconception`, `alternatives`, `session_ids`.

## Options considered

- **Derived property** (chosen): Compute `signals` in code from the existing fields; no new LLM output.
- **Stored field with citations**: The LLM outputs each signal with the transcript line it came from.

## Decision

Derived property

## Tradeoffs

Signals cannot disagree with the fields they come from, but cannot cite the exact line; `recurred` fires only once the `updates` path appends to `session_ids`.
