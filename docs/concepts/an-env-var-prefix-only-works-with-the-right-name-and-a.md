---
title: "An env var prefix only works with the right name and a `$`"
kind: "debug"
category: "Hooks and plugins"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "Only the hook command uses the prefix: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "The hook silently fails on every session end; no session is captured until someone checks the log.", "grade": 2}, "centrality": {"reason": "Specific shell bug; a detail hidden by fail-open", "grade": 1}, "level": {"reason": "Setting the right env var name and expanding with $ is shell basics.", "grade": 0}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L429"}]
tags: ["shell", "hooks"]
---

# An env var prefix only works with the right name and a `$`

## Explanation

The hook command had `PYTHON="{CLAUDE_PLUGIN_ROOT}" uv run ...`. `PYTHON=` sets a variable nothing reads, and `{CLAUDE_PLUGIN_ROOT}` without `$` is literal text, so the import fix did nothing and fail-open hid the `ModuleNotFoundError`. It must be `PYTHONPATH="${CLAUDE_PLUGIN_ROOT}"`.

## Why it came up

Review of the dev's `hooks.json`.
