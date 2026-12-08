---
number: 66
title: "Run the drift check as two blind subagent extractions"
date: 2026-12-04
status: "accepted"
source: {kind: "transcript", ref: "0533bd23-2473-4388-a5bd-83fa056cc10c:L79-99"}
---

# 0066. Run the drift check as two blind subagent extractions

## Context

The rubric check needs two extractions of `986bed3c` that cannot see each other or the golden set in DESIGN.md.

## Options considered

- **Extract twice in this session**: The second run sees the first, so drift becomes meaningless.
- **Two parallel subagents** (chosen): Each extracts in its own context and cannot read DESIGN.md.

## Decision

Two parallel subagents

## Tradeoffs

Each agent costs about 72K tokens, and parallel agents share the scratchpad, so their files can collide.
