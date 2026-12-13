---
title: "Idempotent setup with `exist_ok=True`"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "`course init`, `adr` and `notes` create directories this way: 3 of 9.", "grade": 2}, "gap_cost": {"reason": "Dev omits `exist_ok`; a second `init` crashes with FileExistsError on first rerun, fixed in one argument.", "grade": 1}, "centrality": {"reason": "Opens the section on operations safe to rerun.", "grade": 2}, "level": {"reason": "mkdir exist_ok for idempotent setup is beginner usage.", "grade": 0}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L141"}]
tags: ["files", "python"]
---

# Idempotent setup with `exist_ok=True`

## Explanation

`mkdir(parents=True, exist_ok=True)` creates missing directories and does nothing if they exist, so `init` can be re-run without crashing. An idempotent operation leaves the same state however many times it runs.

## Why it came up

First chunk of `course.py`.
