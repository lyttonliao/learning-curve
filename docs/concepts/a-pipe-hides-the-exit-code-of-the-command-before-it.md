---
title: "A pipe hides the exit code of the command before it"
kind: "debug"
category: "Building CLIs"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "The gate runs `pytest` this way: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "A failing test is committed; seen on the next run and undone with an amend.", "grade": 2}, "centrality": {"reason": "A detail inside the section on exit codes.", "grade": 1}, "level": {"reason": "Pipeline exit status is the last command's; pipefail is a shell gotcha learned in practice.", "grade": 1}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c", "83c2eeb8-1d37-4c3f-be80-5d0dc6b33e3d"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L638-652"}, {"kind": "transcript", "ref": "83c2eeb8-1d37-4c3f-be80-5d0dc6b33e3d:L412"}]
tags: ["shell", "ci"]
---

# A pipe hides the exit code of the command before it

## Explanation

A shell pipeline's exit status is its last command's. `pytest -q | tail` exits 0 when `tail` succeeds, so `&& git commit` ran with a failing test, twice. Chain the gate with `&&` and no pipe, or set `pipefail` so any failing stage fails the pipeline.

## Why it came up

Committing a chunk while trimming pytest's output; later, dropping a pipe through `wc` from the batch 2 write script.
