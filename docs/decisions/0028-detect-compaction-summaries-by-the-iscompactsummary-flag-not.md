---
number: 28
title: "Detect compaction summaries by the `isCompactSummary` flag, not a text prefix"
date: 2026-11-26
status: "accepted"
source: {kind: "transcript", ref: "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L247-257"}
---

# 0028. Detect compaction summaries by the `isCompactSummary` flag, not a text prefix

## Context

ADR 0026 drops compaction summaries by the prefix `This session is being continued`, which would also drop a dev message that starts with those words.

## Options considered

- **Text prefix**: Match the summary's opening words in `_NOISE_PREFIXES`.
- **Author check**: Drop entries the model wrote; but the summary is recorded with `type: user` and `role: user`.
- **isCompactSummary flag** (chosen): Skip entries the harness marks with `isCompactSummary`, beside the existing `isMeta` check.

## Decision

isCompactSummary flag

## Tradeoffs

A dev message can never trigger the flag, but the field is undocumented: a rename in Claude Code leaks the summary back into the digest silently.
