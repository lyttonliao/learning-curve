---
title: "`uv run --project` needs the package importable"
kind: "debug"
category: "Python tooling"
part: "tools"
importance: 8
rubric: {"usage": {"reason": "The hook and the skill call every module through `uv run --project`: 8 of 9.", "grade": 3}, "gap_cost": {"reason": "The hook fails with ModuleNotFoundError on every session end and fail-open hides it; sessions go uncaptured until noticed, recoverable only by backfill within 30 days.", "grade": 2}, "centrality": {"reason": "A uv packaging detail.", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L95"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L367"}]
tags: ["uv", "packaging"]
---

# `uv run --project` needs the package importable

## Explanation

`python -m learning_curve.validate` failed with `ModuleNotFoundError` under `uv run --project <plugin-root>` from another directory: `pyproject.toml` had no build system, so the package was not installed, and `pythonpath = ["."]` only helps pytest. Fixes: a `[build-system]` section plus `uv sync`, or `PYTHONPATH` set in each hook and skill command.

## Why it came up

Found while running the demo from a scratch directory.
