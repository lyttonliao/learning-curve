---
number: 76
title: "Importance becomes three graded dimensions, not a first-yes ladder"
date: 2026-12-06
status: "accepted"
source: {kind: "transcript", ref: "6a9fdc9c-0206-4024-852f-2d06e022e086:L393-409"}
---

# 0076. Importance becomes three graded dimensions, not a first-yes ladder

## Context

First-yes-wins forced three questions measuring different things (reach, dependency, review risk) into one ladder: lockfiles outranked the validators the app is built on.

## Options considered

- **First-yes ladder**: Yes/no foundational, mechanism, pitfall; the first yes sets level 4 to 1.
- **Rank within a part**: Let `part` own reach and cut level 4 to dependency.
- **Graded dimensions** (chosen): `usage`, `gap_cost` and `leverage` each graded 0-3 against anchors, combined in code.

## Decision

Graded dimensions

## Tradeoffs

Scales agree less than yes/no answers unless every level is anchored, and the golden set changes shape to the dev's rankings.
