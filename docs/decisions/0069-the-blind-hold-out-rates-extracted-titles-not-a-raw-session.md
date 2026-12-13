---
number: 69
title: "The blind hold-out rates extracted titles, not a raw session"
date: 2026-12-04
status: "accepted"
source: {kind: "transcript", ref: "0533bd23-2473-4388-a5bd-83fa056cc10c:L346-356"}
---

# 0069. The blind hold-out rates extracted titles, not a raw session

## Context

An honest agreement number needs a session the rubric was never tuned on, rated by the dev before seeing any computed levels.

## Options considered

- **Rate a raw session by hand**: The dev lists and rates a new session's concepts before any extractor run.
- **Rate extracted titles blind** (chosen): A subagent extracts `601fbf50`; the dev rates only titles and explanations, with no levels shown.

## Decision

Rate extracted titles blind

## Tradeoffs

No matching step, so a single rater's judgment drops out, but it cannot measure recall: the dev sees only what the extractor found.
