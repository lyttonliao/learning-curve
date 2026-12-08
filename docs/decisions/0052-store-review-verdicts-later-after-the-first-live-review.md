---
number: 52
title: "Store review verdicts later, after the first live review"
date: 2026-12-01
status: "provisional"
source: {kind: "transcript", ref: "9b32ddf7-040f-498f-b40c-713ee06a51dd:L83-86"}
upgrade_trigger: "The step 6 live run shows which review fields matter."
---

# 0052. Store review verdicts later, after the first live review

## Context

Each confirm, edit or reject in review is a human label on one extractor output, usable as eval data.

## Options considered

- **Build it now**: A new CLI and storage format for review verdicts in step 5.
- **Open question, build after step 6** (chosen): Record it in DESIGN.md and build it once a real review shows which fields matter.

## Decision

Open question, build after step 6

## Tradeoffs

Verdicts from the first reviews are not stored; the format is designed from a real review instead of guessed.

## Upgrade trigger

The step 6 live run shows which review fields matter.
