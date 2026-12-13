---
title: "A killed process cannot log its own death"
kind: "concept"
category: "Hooks and plugins"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "Only the SessionEnd hook (`course session-end`) writes markers: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Without markers a killed hook leaves no trace; lost captures cannot be diagnosed and recur until someone reproduces them by hand.", "grade": 2}, "centrality": {"reason": "Opens the section on observing failures a process cannot report.", "grade": 2}, "level": {"reason": "SIGKILL cannot be trapped, so log start/finish markers to detect kills; a failure-mode concern.", "grade": 2}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L608"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L641"}]
tags: ["hooks", "logging"]
---

# A killed process cannot log its own death

## Explanation

A hook killed by its 10 s timeout gets `SIGKILL`, which cannot be trapped, so it cannot write an error. It can log that it started: each run writes `started <session>` and `finished exit=<code>`, so a `started` with no `finished` means it was killed, and no `started` means it never ran. This also tells "never ran" from "not opted in" from "crashed".

## Why it came up

Closing the hook's remaining logging gaps.
