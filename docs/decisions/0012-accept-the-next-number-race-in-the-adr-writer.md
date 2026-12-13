---
number: 12
title: "Accept the next-number race in the ADR writer"
date: 2026-11-22
status: "provisional"
source: {kind: "transcript", ref: "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L577-587"}
upgrade_trigger: "Several writers at once (parallel sessions or CI jobs), or numbers used as identifiers."
---

# 0012. Accept the next-number race in the ADR writer

## Context

`write_adr` computes the next number, then creates the file; concurrent writers with different titles can pick the same number.

## Options considered

- **Accept for now** (chosen): Single-user CLI with a confirm step; worst case is a visible duplicate number, and `x` mode never overwrites.
- **Lock**: Serializes writers; fixes concurrent numbering.
- **Retry on FileExistsError**: Fixes same-title collisions only; different titles still share a number.

## Decision

Accept for now

## Tradeoffs

No locking code, at the risk of duplicate numbers that break `superseded-by-NNNN` links if writers run in parallel.

## Upgrade trigger

Several writers at once (parallel sessions or CI jobs), or numbers used as identifiers.
