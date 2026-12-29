---
number: 87
title: "Group notes for selection by part, then category"
date: 2026-12-11
status: "superseded-by-0104"
source: {kind: "commit", ref: "b76c767"}
upgrade_trigger: "Chapters and sections exist: group by section instead (ADR 0086's trigger)."
---

# 0087. Group notes for selection by part, then category

## Context

The selection list (ADR 0086) groups notes by category, but the 14 category names span parts: Pipeline design holds 3 fundamentals, 18 project and 2 tools notes. Chapters and sections do not exist yet, so they cannot be the groups.

## Options considered

- **Part, then category** (chosen): 25 groups, matching DESIGN section 3: within a part, notes group into categories.
- **Category only**: 14 groups with the part as a tag per note; Pipeline design becomes one 23-note group, near ADR 0086's 25-note trigger.

## Decision

Part, then category

## Tradeoffs

A category name appears under up to three parts, so one topic is split across the list.

## Upgrade trigger

Chapters and sections exist: group by section instead (ADR 0086's trigger).
