---
number: 30
title: "Extract structured concept notes, not only a decision log"
date: 2026-11-26
status: "accepted"
source: {kind: "transcript", ref: "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L425-463"}
---

# 0030. Extract structured concept notes, not only a decision log

## Context

The course must teach the concepts, tradeoffs and fundamentals met during development, not only decisions, and the 2,000-character cap was losing them.

## Options considered

- **Summary-based**: Feed a compaction-style free-form summary; no validation or citations.
- **Full transcript every time**: Generate each quiz from the raw transcript.
- **Structured notes with citations** (chosen): Extract once per session into validated concept notes with `L<n>` refs; quizzes read only notes.

## Decision

Structured notes with citations

## Tradeoffs

One extraction pass per session and a schema to maintain; `Decision` and the ADR writer become one kind of record.
