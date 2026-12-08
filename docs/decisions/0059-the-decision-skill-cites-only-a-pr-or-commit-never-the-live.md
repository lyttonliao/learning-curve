---
number: 59
title: "The `decision` skill cites only a PR or commit, never the live session"
date: 2026-12-02
status: "accepted"
source: {kind: "transcript", ref: "e695e8d2-658f-462a-aa15-2109d7e5a255:L343-358"}
---

# 0059. The `decision` skill cites only a PR or commit, never the live session

## Context

The skill cited the live session as `${CLAUDE_SESSION_ID}:L1`, but the transcript copy only exists after the SessionEnd hook, so the new `--session` check could not validate it.

## Options considered

- **`session` source kind**: Cite the whole session by id, with no line check.
- **`--transcript <path>`**: Point `validate` at the live JSONL; the skill rebuilds Claude Code's project-dir path encoding.
- **End the session first** (chosen): Cite only a PR or commit; otherwise extract the decision with `/learning-curve` once the session is archived.

## Decision

End the session first

## Tradeoffs

A decision with no PR or commit waits for the session to end. A live transcript is still growing, so line refs into it have nothing fixed to point at; no new kind, and `${CLAUDE_SESSION_ID}` is no longer needed.
