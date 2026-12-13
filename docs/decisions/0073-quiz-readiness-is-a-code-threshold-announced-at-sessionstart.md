---
number: 73
title: "Quiz readiness is a code threshold announced at SessionStart"
date: 2026-12-04
status: "accepted"
source: {kind: "transcript", ref: "562f8231-d95b-4653-aad7-25d755f162a8:L201-279"}
---

# 0073. Quiz readiness is a code threshold announced at SessionStart

## Context

The dev proposed that the AI decide after each session, at SessionEnd, whether enough material has built up for a quiz.

## Options considered

- **AI decides at SessionEnd**: Extract in the SessionEnd hook and let a model judge readiness.
- **Code threshold at SessionStart** (chosen): Count unquizzed notes at high importance per category; a SessionStart hook prints one line.

## Decision

Code threshold at SessionStart

## Tradeoffs

Readiness only counts written notes, so if the user skips the extract and review step it never triggers; the breakpoint N is still open.
