---
title: "Read `$?` before running anything else"
kind: "debug"
category: "Hooks and plugins"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "Only the hook command in `hooks.json` (`course session-end`) reads it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "The log records exit 0 for a failed hook, misleading diagnosis until the command is rerun by hand.", "grade": 1}, "centrality": {"reason": "A shell detail inside failure logging.", "grade": 1}, "level": {"reason": "Capture $? before running anything else; shell gotcha.", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L598"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L8"}]
tags: ["shell"]
---

# Read `$?` before running anything else

## Explanation

`$?` holds the exit status of the last command. The first logging version ran `$(date)` before reading it, so `uv` missing logged `exited 0` instead of `127`. Capture `rc=$?` first, then build the log line.

## Why it came up

Testing the hook's failure logging.
