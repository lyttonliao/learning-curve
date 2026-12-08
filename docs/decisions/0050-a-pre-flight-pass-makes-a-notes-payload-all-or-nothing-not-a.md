---
number: 50
title: "A pre-flight pass makes a notes payload all-or-nothing, not a staged atomic write"
date: 2026-12-01
status: "accepted"
source: {kind: "transcript", ref: "f7710491-3143-44c8-b144-6ad569bbbbbd:L277-379"}
---

# 0050. A pre-flight pass makes a notes payload all-or-nothing, not a staged atomic write

## Context

A payload `[A, B]` where B's slug is taken wrote A, then failed on B; rerunning the fixed payload then failed on A's own slug.

## Options considered

- **Pre-flight** (chosen): Split `write_concept` into `plan_concept` (every check, no write) and the write; plan every concept before writing any.
- **Staged atomic write**: Write every note to a temporary directory and `os.replace` each into place, or stage and commit the notes in git, so a failure can be undone.

## Decision

Pre-flight

## Tradeoffs

Removes every predictable failure (taken slug, missing note, dropped section, duplicate target) at notes-per-session scale. A full disk or permission error mid-batch, or a concurrent edit to an updated note, can still leave a partial write.
