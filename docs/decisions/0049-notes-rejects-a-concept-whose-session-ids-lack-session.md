---
number: 49
title: "`notes` rejects a concept whose `session_ids` lack `--session`"
date: 2026-11-30
status: "accepted"
source: {kind: "transcript", ref: "f7710491-3143-44c8-b144-6ad569bbbbbd:L98-101"}
---

# 0049. `notes` rejects a concept whose `session_ids` lack `--session`

## Context

`notes --session S` validates one session's concepts against that session's digest. A concept could arrive whose `session_ids` does not include `S`.

## Options considered

- **Reject it** (chosen): Return a `session_missing` validation error; the payload claims a session it was not built from.
- **Add S automatically**: Append `S` to `session_ids`, silently fixing up model output.

## Decision

Reject it

## Tradeoffs

The model must fix its own payload instead of the CLI patching it. Concepts with transcript refs already fail the two citation validators, so the check only catches concepts whose sources are all `pr` or `inferred`.
