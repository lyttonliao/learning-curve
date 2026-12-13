---
number: 32
title: "Split long digests at exchange boundaries; build no chunker yet"
date: 2026-11-26
status: "provisional"
source: {kind: "transcript", ref: "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L466-471"}
upgrade_trigger: "A digest passes about 100,000 characters."
---

# 0032. Split long digests at exchange boundaries; build no chunker yet

## Context

A digest too large for one extraction pass must be split; the dev proposed question/response boundaries.

## Options considered

- **Per message**: Too small; many entries are one line.
- **Fixed size**: Cuts topics in half.
- **LLM topic detection**: An extra model call before extraction.
- **Per exchange** (chosen): One user prompt plus the replies until the next; repeat the last exchange at the next chunk's start.

## Decision

Per exchange

## Tradeoffs

No chunker code until needed; one session's digest is about 15,000 tokens and fits in one pass.

## Upgrade trigger

A digest passes about 100,000 characters.
