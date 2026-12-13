---
number: 75
title: "An update cannot change a note's part"
date: 2026-12-05
status: "accepted"
source: {kind: "transcript", ref: "6a9fdc9c-0206-4024-852f-2d06e022e086:L220-225"}
---

# 0075. An update cannot change a note's part

## Context

An `updates:` payload could change a note's `part` without error; `category` already had a guard.

## Options considered

- **Allow it**: Re-rating may move a note between parts.
- **Refuse it, as for category** (chosen): `plan_concept` rejects an update whose part differs from the note's.

## Decision

Refuse it, as for category

## Tradeoffs

A wrong part stays until fixed by hand, and `read_front` needs a `part:` line on every note.
