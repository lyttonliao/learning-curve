---
number: 17
title: "PYTHONPATH prefix instead of a build system"
date: 2026-11-24
status: "superseded-by-0034"
source: {kind: "transcript", ref: "c683d3df-d28b-44ba-8e33-93fbc8982722:L367"}
---

# 0017. PYTHONPATH prefix instead of a build system

## Context

`uv run --project` does not put the package on the import path because `pyproject.toml` has no build system.

## Options considered

- **PYTHONPATH prefix** (chosen): One line in each hook and skill command, no install step.
- **[build-system] plus uv sync**: Install the package so it imports anywhere.

## Decision

PYTHONPATH prefix

## Tradeoffs

No packaging setup, but every command that calls the scripts must repeat the prefix.
