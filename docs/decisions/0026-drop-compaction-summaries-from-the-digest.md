---
number: 26
title: "Drop compaction summaries from the digest"
date: 2026-11-25
status: "accepted"
source: {kind: "transcript", ref: "a58a1084-601e-4cd9-8979-d86f425c460e:L276-286"}
---

# 0026. Drop compaction summaries from the digest

## Context

After a context overflow Claude Code injects a 14k-character summary as a `user` entry.

## Options considered

- **Drop** (chosen): Add `This session is being continued` to the noise prefixes.
- **Keep**: Leave it in the digest as a user entry.

## Decision

Drop

## Tradeoffs

The digest loses the summary, whose original messages are in the earlier session's transcript, queued on its own; it no longer attributes model-written text to the dev.
