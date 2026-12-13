---
number: 81
title: "usage grades the share of entry points that run through a concept"
date: 2026-12-06
status: "accepted"
source: {kind: "transcript", ref: "6a9fdc9c-0206-4024-852f-2d06e022e086:L1182-1190"}
---

# 0081. usage grades the share of entry points that run through a concept

## Context

Graders counted different units for the same fact, such as one branch versus three CLIs.

## Options considered

- **Count lines**: Where the concept is written.
- **Count dependent code paths**: Paths that rely on the concept.
- **Share of entry points** (chosen): Commands, routes, hooks or jobs whose execution passes through it.

## Decision

Share of entry points

## Tradeoffs

The grade is stored, so it drifts as entry points are added.
