---
number: 33
title: "Commit concept notes in `docs/concepts/`"
date: 2026-11-26
status: "accepted"
source: {kind: "transcript", ref: "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L466-471"}
---

# 0033. Commit concept notes in `docs/concepts/`

## Context

Concept notes need a home; transcripts stay gitignored because they may hold secrets.

## Options considered

- **docs/concepts** (chosen): Committed next to the ADRs; the course survives a clone.
- **.course/**: Gitignored with the transcripts as derived data.

## Decision

docs/concepts

## Tradeoffs

Notes are LLM-written, so each is confirmed before it is written and committed.
