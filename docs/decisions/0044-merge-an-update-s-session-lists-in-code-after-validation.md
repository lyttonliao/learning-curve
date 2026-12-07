---
number: 44
title: "Merge an update's session lists in code, after validation"
date: 2026-11-29
status: "accepted"
source: {kind: "transcript", ref: "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L138"}
---

# 0044. Merge an update's session lists in code, after validation

## Context

A concept with `updates: <slug>` must add its session to an existing note, but the old refs would fail `check_refs_are_entry_markers`, which only has the current session's markers.

## Options considered

- **LLM rewrites the whole note**: The extractor returns the merged lists along with the prose.
- **Code merges after validation** (chosen): The writer reads the old `session_ids` and `sources`, appends new ones without duplicates, and builds the note with `model_copy(update=...)`.

## Decision

Code merges after validation

## Tradeoffs

The LLM cannot drop an old session, but `model_copy` skips validation, so a misspelled key in `update=` gets through; the prose is only as good as the prompt.
