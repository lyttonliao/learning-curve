---
title: "`uv run --project` needs the package importable"
kind: "debug"
category: "Python tooling"
part: "tools"
importance: 8
rubric: {"usage": {"reason": "The hook and the skills call every module through `uv run --project`: 16 of 17 (every entry point but `pytest`).", "grade": 3}, "gap_cost": {"reason": "The hook fails with ModuleNotFoundError on every session end and fail-open hides it; sessions go uncaptured until noticed, recoverable only by backfill within 30 days.", "grade": 2}, "centrality": {"reason": "A uv packaging detail.", "grade": 1}, "level": {"reason": "uv run --project needs a build system to install the package; tooling gotcha.", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722", "b527d9b4-0b65-4f5f-8102-34898b24483c"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L95"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L367"}, {"kind": "transcript", "ref": "b527d9b4-0b65-4f5f-8102-34898b24483c:L104"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0017-pythonpath-prefix-instead-of-a-build-system.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0034-add-a-build-system-instead-of-the-pythonpath-prefix.md:L18"}, {"kind": "code", "ref": "6c3f50b:README.md:L14"}, {"kind": "code", "ref": "6c3f50b:pyproject.toml:L9-11"}, {"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L16"}, {"kind": "commit", "ref": "1dfe9b0"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L8"}, {"kind": "commit", "ref": "01ed28a"}]
tags: ["uv", "packaging"]
---

# `uv run --project` needs the package importable

## Explanation

`python -m learning_curve.validate` failed with `ModuleNotFoundError` under `uv run --project <plugin-root>` from another directory: `pyproject.toml` had no build system, so the package was not installed, and `pythonpath = ["."]` only helps pytest. Fixes: a `[build-system]` section plus `uv sync`, or `PYTHONPATH` set in each hook and skill command. With `[build-system]` (hatchling), `uv run --project` installs the package as an editable link to the source, so imports resolve from any working directory and the `PYTHONPATH` prefix is redundant.

## Why it came up

Found while running the demo from a scratch directory. Later, dropping the redundant `PYTHONPATH` from the SessionEnd hook.
