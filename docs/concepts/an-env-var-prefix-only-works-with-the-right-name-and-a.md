---
title: "An env var prefix needs the exact variable name and a `$`, or it silently does nothing"
kind: "debug"
category: "Hooks and plugins"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "Context only: commit 01ed28a dropped the prefix from the hook command, so no entry point uses it: 0 of 17.", "grade": 0}, "gap_cost": {"reason": "The hook silently fails on every session end; no session is captured until someone checks the log.", "grade": 2}, "centrality": {"reason": "Specific shell bug; a detail hidden by fail-open", "grade": 1}, "level": {"reason": "Setting the right env var name and expanding with $ is shell basics.", "grade": 0}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L429"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L8"}, {"kind": "commit", "ref": "01ed28a"}]
tags: ["shell", "hooks"]
---

# An env var prefix needs the exact variable name and a `$`, or it silently does nothing

## Explanation

The hook command had `PYTHON="{CLAUDE_PLUGIN_ROOT}" uv run ...`. `PYTHON=` sets a variable nothing reads, and `{CLAUDE_PLUGIN_ROOT}` without `$` is literal text, so the import fix did nothing and fail-open hid the `ModuleNotFoundError`. It needed `PYTHONPATH="${CLAUDE_PLUGIN_ROOT}"`, until a build system made the prefix redundant and it was dropped.

## Why it came up

Review of the dev's `hooks.json`.
