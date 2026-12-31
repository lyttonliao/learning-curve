---
number: 107
title: "Quiz answers go in a per-reader append-only log; each note's state is derived on read"
date: 2026-12-30
status: "accepted"
source: {kind: "commit", ref: "c46c69b"}
---

# 0107. Quiz answers go in a per-reader append-only log; each note's state is derived on read

## Context

Quiz results must outlive a session and drive which notes `quiz next` offers, and later spaced review. Answers belong to one reader: committing them would put that reader's wrong answers in a shared repo. A question can test several notes of one section, so one answer can settle more than one note.

## Options considered

- **Append-only log, state derived** (chosen): `.course/quiz.jsonl`, gitignored; one line per graded answer listing every note it tests; `quiz status` takes each note's latest verdict.
- **Stored state per note**: A JSON map from note to state, rewritten on every answer: a read-modify-write, and the answer history is lost.
- **Committed log in docs/**: Shared across readers, but publishes one reader's wrong answers in the repo.

## Decision

Append-only log, state derived

## Tradeoffs

Every read replays the whole log. A torn line is skipped without a warning, so a schema change after real data exists would silently drop old answers. One verdict covers every listed note, so a partial answer re-asks a note the reader got right.
