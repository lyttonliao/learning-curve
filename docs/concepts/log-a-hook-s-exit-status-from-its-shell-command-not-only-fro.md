---
title: "Log a hook's exit status from its shell command, not only from Python"
kind: "concept"
category: "Hooks and plugins"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "`course session-end`, the hook: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev logs only in Python; a missing `uv` breaks capture with no log line, found days later when the queue is empty.", "grade": 2}, "centrality": {"reason": "A detail inside the section on observing hooks.", "grade": 1}, "level": {"reason": "Observing a failure from outside the failing process is learned owning a system.", "grade": 2}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L8"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L238-243"}, {"kind": "commit", "ref": "90d16e4"}, {"kind": "commit", "ref": "0e9854a"}]
tags: ["hooks", "logging"]
---

# Log a hook's exit status from its shell command, not only from Python

## Explanation

The hook command appends stderr to `~/.learning-curve/hook.log` and writes `finished exit=<rc>` itself. A Python `except` logs only once Python has started and imported `learning_curve`: `uv: command not found` or a `ModuleNotFoundError` happens before any handler exists. The shell wrapper sees every exit status, so a broken install leaves a nonzero exit line in the log instead of nothing.

## Why it came up

The hook fails open, so errors were invisible; the logging commit records the exit status in the command to cover failures before `main` runs.
