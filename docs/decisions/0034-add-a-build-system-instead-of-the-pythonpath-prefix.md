---
number: 34
title: "Add a build system instead of the PYTHONPATH prefix"
date: 2026-11-26
status: "accepted"
source: {kind: "transcript", ref: "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L761-1002"}
---

# 0034. Add a build system instead of the PYTHONPATH prefix

## Context

ADR 0017 chose a PYTHONPATH prefix in every hook and skill command because `pyproject.toml` had no build system.

## Options considered

- **PYTHONPATH prefix**: Keep repeating the prefix in each command.
- **[build-system] with hatchling** (chosen): Install the package so `uv run --project` imports it anywhere.

## Decision

[build-system] with hatchling

## Tradeoffs

A packaging section to maintain; the pytest `pythonpath` workaround and the hook prefix become redundant.
