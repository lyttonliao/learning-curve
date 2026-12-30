---
title: "A killed process cannot log its own death"
kind: "concept"
category: "Hooks and plugins"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "Only the SessionEnd hook (`course session-end`) writes markers: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Without markers a killed hook leaves no trace; lost captures cannot be diagnosed and recur until someone reproduces them by hand.", "grade": 2}, "centrality": {"reason": "Opens the section on observing failures a process cannot report.", "grade": 2}, "level": {"reason": "SIGKILL cannot be trapped, so log start/finish markers to detect kills; a failure-mode concern.", "grade": 2}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L608"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L641"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0019-start-and-finish-markers-in-the-hook-log-skip-rotation-and-a.md:L13-17"}, {"kind": "commit", "ref": "0e9854a"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md:L17"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md:L26"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L8"}, {"kind": "commit", "ref": "b59e0d6"}]
tags: ["hooks", "logging"]
---

# A killed process cannot log its own death

## Explanation

A hook killed at its 1.5 s time limit gets `SIGKILL`, which cannot be trapped, so it cannot write an error. It can log that it started: each run writes `[<pid>] started` and `[<pid>] finished exit=<code>`, so a `started` with no `finished` means it was killed, and no `started` means it never ran. This also tells "never ran" from "not opted in" from "crashed".

## Why it came up

Closing the hook's remaining logging gaps.
