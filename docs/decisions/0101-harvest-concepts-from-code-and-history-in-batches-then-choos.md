---
number: 101
title: "Harvest concepts from code and history in batches, then choose chapters"
date: 2026-12-22
status: "accepted"
source: {kind: "commit", ref: "805110c"}
---

# 0101. Harvest concepts from code and history in batches, then choose chapters

## Context

DESIGN 1b planned chapter detection from commits: group commits, one group per chapter. Commits are small and say what changed, not which concept it relies on; the code shows the concept. Session notes cite only transcripts, so 142 of 148 notes make claims about code that nothing checks.

## Options considered

- **Detect chapters from commit groups**: Each group of commits becomes a chapter; evaluated by precision/recall on labeled groups.
- **Harvest concepts, then choose chapters** (chosen): Read code with its history in aggregate, by area; pool concept notes that cite their evidence (code by default, a doc, ADR or manifest entry for a concept no line shows); rank, then group the kept notes into topic chapters. Holistic mode reads the whole codebase; incremental mode reads the work since the last harvest, and the model judges when it holds a concept vital to the codebase.

## Decision

Harvest concepts, then choose chapters

## Tradeoffs

A harvest reads more than one diff, so it costs more per run, and the model, not a fixed count, decides when a harvest is worth asking for, so the prompt can come too early or too late.
