---
number: 88
title: "Break importance ties by higher gap_cost, then slug"
date: 2026-12-11
status: "provisional"
source: {kind: "commit", ref: "b76c767"}
upgrade_trigger: "Quiz results show the dev prefers a different order."
---

# 0088. Break importance ties by higher gap_cost, then slug

## Context

Within a selection group, notes sort by importance, highest first. 90 of the 143 notes share their importance with another note in the same group, so the tiebreaker sets most of the order.

## Options considered

- **Higher gap_cost, then slug** (chosen): Severity first: of two equally important notes, the one whose gap breaks more comes first; slug makes the order deterministic.
- **Lower level, then slug**: Easier note first, so a group reads roughly in learning order; ignores severity.
- **Slug only**: Alphabetical: deterministic but carries no meaning.

## Decision

Higher gap_cost, then slug

## Tradeoffs

When gap_cost also ties, the order is alphabetical, which says nothing about the notes.

## Upgrade trigger

Quiz results show the dev prefers a different order.
