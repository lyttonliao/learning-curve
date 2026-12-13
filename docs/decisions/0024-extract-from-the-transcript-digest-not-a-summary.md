---
number: 24
title: "Extract from the transcript digest, not a summary"
date: 2026-11-25
status: "accepted"
source: {kind: "transcript", ref: "a58a1084-601e-4cd9-8979-d86f425c460e:L154-159"}
---

# 0024. Extract from the transcript digest, not a summary

## Context

The digest costs about 15-20k tokens per session; the dev asked whether a summary would be better input.

## Options considered

- **Transcript digest** (chosen): Conversation text keyed by raw line.
- **Model-written summary**: Shorter input for extraction.

## Decision

Transcript digest

## Tradeoffs

More tokens per session, but a summary drops rejected alternatives and pushback, cannot carry `L<n>` citations, and costs its own LLM call.
