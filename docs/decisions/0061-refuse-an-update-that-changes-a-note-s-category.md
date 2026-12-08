---
number: 61
title: "Refuse an update that changes a note's category"
date: 2026-12-03
status: "accepted"
source: {kind: "transcript", ref: "4c397b59-1599-4c59-a9a0-25bdc88630ac:L89-188"}
---

# 0061. Refuse an update that changes a note's category

## Context

`read_front` parsed only `session_ids` and `sources`, so an `updates` payload could silently move a note to another category.

## Options considered

- **Refuse the update** (chosen): `plan_concept` raises when the payload's category differs from the note's; the error names the category to reuse.
- **Flag the move in review**: The review shows "moves X to Y" and the user decides.

## Decision

Refuse the update

## Tradeoffs

Categories stay stable and a mismatch, which can mean `updates` points at the wrong note, is surfaced; renaming a category needs its own path. The flag option depends on the model reporting the move.
