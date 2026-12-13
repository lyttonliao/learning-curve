---
number: 89
title: "Store the reader's note picks as overrides of the level default"
date: 2026-12-11
status: "accepted"
source: {kind: "commit", ref: "97f1626"}
---

# 0089. Store the reader's note picks as overrides of the level default

## Context

course list starts each note checked or unchecked from the reader's level (ADR 0086). The reader's own checks and unchecks must persist, and new notes arrive with every extraction batch, so the stored form decides what a note added after the reader picked looks like.

## Options considered

- **Overrides only** (chosen): .course/selection.json holds only the slugs the reader explicitly checked or unchecked; every other note, including a new one, gets the level default.
- **Full checked list**: .course/selection.json holds every checked slug; a new note stays unchecked until picked, and a level change does nothing to past picks.
- **Defer storage**: Save nothing; the reader picks again each time a course is generated.

## Decision

Overrides only

## Tradeoffs

An explicit pick always wins, even one equal to the default, so a later level change does not re-default notes the reader picked. A slug hand-edited into both lists resolves to checked.
