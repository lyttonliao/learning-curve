---
number: 91
title: "Make --session optional instead of adding a --code flag"
date: 2026-12-13
status: "accepted"
source: {kind: "commit", ref: "8212a45"}
---

# 0091. Make --session optional instead of adding a --code flag

## Context

notes and validate required --session to build the transcript marker context. A code-only note has no session, so the CLI needed a way to load notes whose sources are only code or commits.

## Options considered

- **Optional --session** (chosen): Without --session the CLI passes an empty marker set, so code refs load and any transcript ref is rejected.
- **--code flag**: A new flag switches notes and validate into a code-only mode: a second code path, plus a rule for --code combined with --session.

## Decision

Optional --session

## Tradeoffs

Less code: one load path instead of a code-mode branch in every CLI, and the code/transcript split stays in the validators that dispatch on Source.kind. A transcript extraction run without --session fails on its refs instead of on a missing argument, so that error is less direct.
