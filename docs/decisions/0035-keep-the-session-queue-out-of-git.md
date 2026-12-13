---
number: 35
title: "Keep the session queue out of git"
date: 2026-11-27
status: "accepted"
source: {kind: "transcript", ref: "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L1314-1371"}
---

# 0035. Keep the session queue out of git

## Context

`.course/` showed as untracked; the queue is per-machine state.

## Options considered

- **Commit the queue**: Track `staged/queue.jsonl` with the repo.
- **Ignore queue.jsonl** (chosen): `init` writes `staged/queue.jsonl` into `.course/.gitignore`.
- **Ignore all of staged/**: Also hides any staged notes.

## Decision

Ignore queue.jsonl

## Tradeoffs

Every project that runs `init` gets the rule; staged notes remain committable if that is ever wanted.
