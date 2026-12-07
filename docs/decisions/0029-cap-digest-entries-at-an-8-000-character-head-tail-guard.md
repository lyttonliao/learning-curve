---
number: 29
title: "Cap digest entries at an 8,000-character head+tail guard"
date: 2026-11-26
status: "accepted"
source: {kind: "transcript", ref: "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L417-422"}
---

# 0029. Cap digest entries at an 8,000-character head+tail guard

## Context

The 2,000-character head-only cap from ADR 0023 was sized for decisions; with concept notes in scope it cut 27 entries, all long explanations, and head-only clipping loses a conclusion stated last. The compaction flag now removes the 16k entry the cap was added for.

## Options considered

- **2,000 head-only**: Keep the per-entry cap from ADR 0023.
- **8,000 head+tail guard** (chosen): Clip only runaway entries, keeping head and tail with the marker in the middle.
- **No cap**: Pass every entry whole; a pasted log can flood the digest.

## Decision

8,000 head+tail guard

## Tradeoffs

The digest is about 10-12% larger than with the old cap; normal explanations pass whole, and a pathological entry still loses its middle.
