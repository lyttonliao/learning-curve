---
title: "Exit codes are a CLI's contract with its caller"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 12
rubric: {"usage": {"reason": "Every CLI entry point returns an exit code: 8 of 9.", "grade": 3}, "gap_cost": {"reason": "A CLI returns 0 on an invalid payload; the skill treats it as valid and writes a bad note, found on reading it and undone by hand.", "grade": 2}, "centrality": {"reason": "Core of building CLIs: callers branch on the exit code.", "grade": 3}, "level": {"reason": "Zero vs nonzero exit codes are beginner CLI knowledge.", "grade": 0}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L135"}]
tags: ["cli"]
---

# Exit codes are a CLI's contract with its caller

## Explanation

Zero means success, nonzero failure; shells (`&&`), hooks and Claude's Bash tool branch on it. By convention 1 is a generic error and 2 a usage error, which `argparse` already uses for bad flags. `validate` returns 1 for every failure because the JSON body's `type` distinguishes `json_invalid`, `io_error` and `value_error`; distinct codes are only worth it when a caller must branch without parsing output.

## Why it came up

The dev asked whether returning 0 or 1 is best practice.
