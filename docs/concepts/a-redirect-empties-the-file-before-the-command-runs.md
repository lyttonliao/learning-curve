---
title: "A `>` redirect empties the file before the command runs"
kind: "debug"
category: "Building CLIs"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "`validate --schema` regenerates the schema this way: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev regenerates with a broken build; the committed schema is emptied, the drift test fails, restored from git.", "grade": 1}, "centrality": {"reason": "A detail inside the section on shell plumbing.", "grade": 1}, "level": {"reason": "Shell truncates a redirect target before the command runs; a common mid-level gotcha.", "grade": 1}}
session_ids: ["9b32ddf7-040f-498f-b40c-713ee06a51dd"]
sources: [{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L370-412"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L8"}]
tags: ["shell"]
---

# A `>` redirect empties the file before the command runs

## Explanation

The shell opens and truncates the target of `>` before starting the command. `python -m learning_curve.validate --schema > schemas/decision.schema.json` crashed on a regex typo and left the committed schema empty. Regenerate only once the command works, or write to a temp file and move it.

## Why it came up

Regenerating the schema while a typo was still in `models.py`.
