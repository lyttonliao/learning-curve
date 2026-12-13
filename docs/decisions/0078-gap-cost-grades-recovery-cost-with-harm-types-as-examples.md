---
number: 78
title: "gap_cost grades recovery cost, with harm types as examples"
date: 2026-12-06
status: "accepted"
source: {kind: "transcript", ref: "6a9fdc9c-0206-4024-852f-2d06e022e086:L1025-1048"}
---

# 0078. gap_cost grades recovery cost, with harm types as examples

## Context

Blind graders split on `gap_cost` because "3 = correctness" mixed two criteria; the dev noted that a wrong model shape or architecture never throws an error.

## Options considered

- **Harm-type anchors**: Style, performance, correctness, security.
- **Detectability as its own grade**: Grade how silent a failure is.
- **Recovery cost alone**: Grade what it takes to fix once the gap shows.
- **Recovery cost with harm examples** (chosen): One recovery-cost scale; harm types listed under each level.

## Decision

Recovery cost with harm examples

## Tradeoffs

Early CLI notes rarely reach 3, so `gap_cost` separates them less.
