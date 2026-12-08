---
number: 71
title: "Choose course material per part, manual or auto"
date: 2026-12-04
status: "accepted"
source: {kind: "transcript", ref: "562f8231-d95b-4653-aad7-25d755f162a8:L63-69"}
---

# 0071. Choose course material per part, manual or auto

## Context

The dev wants to let the AI choose a chapter's material instead of picking it.

## Options considered

- **One global switch**: The user or the AI picks material for the whole course.
- **One setting per part** (chosen): `fundamentals`, `tools` and `project` each set `manual` or `auto`.

## Decision

One setting per part

## Tradeoffs

Auto mode is only as good as the ranking, so the importance rewrite must come first.
