---
number: 86
title: "Pick whole categories or single notes inside them before a course is generated"
date: 2026-12-08
status: "superseded-by-0104"
source: {kind: "commit", ref: "0cc22f7"}
upgrade_trigger: "A category grows past about 25 notes, or chapters and sections exist: group by section instead."
---

# 0086. Pick whole categories or single notes inside them before a course is generated

## Context

The user controls what they learn before a course is generated. DESIGN section 5 already lets manual mode pick categories. 143 notes are too many to pick one by one, and a category choice alone cannot drop the one note the user already knows. The 143 notes fall into 14 categories of 2 to 23 notes.

## Options considered

- **Categories only**: Keep section 5's manual mode as is.
- **Notes only**: Pick from the full note list.
- **Categories with uncheckable notes** (chosen): Check or uncheck a whole category in one step, or open it and toggle single notes; notes below the user's level start unchecked.
- **Stack familiarity config**: The user lists tools they know, such as Pydantic, and matching notes drop out.

## Decision

Categories with uncheckable notes

## Tradeoffs

Groups are categories, so a large one (Pipeline design, 23 notes) is long to scan when only a few notes are wanted. No stack-wide shortcut across categories.

## Upgrade trigger

A category grows past about 25 notes, or chapters and sections exist: group by section instead.
