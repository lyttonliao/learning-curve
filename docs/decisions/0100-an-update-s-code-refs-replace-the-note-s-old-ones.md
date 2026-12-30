---
number: 100
title: "An update's code refs replace the note's old ones"
date: 2026-12-21
status: "superseded-by-0106"
source: {kind: "commit", ref: "372f8f2"}
---

# 0100. An update's code refs replace the note's old ones

## Context

Updates merge sources (ADR 0044). Drift review re-cites a note at HEAD through `updates`, so the old code ref stayed beside the new one; it still differs from HEAD, so `code drift` would list the note forever.

## Options considered

- **Replace code refs** (chosen): An update that brings code sources drops the note's old code sources; transcript and commit sources still merge, since they record history.
- **Merge all sources**: Keep ADR 0044's merge for every kind; a re-cited note keeps its stale ref and drift keeps listing it.

## Decision

Replace code refs

## Tradeoffs

An update must cite every code location the note still needs; one it leaves out is lost.
