---
title: "A dry run is the real path with the write cut off"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "Only `notes` has `--check`: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev writes a separate checker; it misses pre-flight, the user approves notes the write then rejects, fixed by a rerun.", "grade": 2}, "centrality": {"reason": "Opens the section on commands with side effects: preview before you write.", "grade": 2}, "level": {"reason": "A dry run should share the real code path so it cannot drift; learned building CLIs.", "grade": 1}}
session_ids: ["9b32ddf7-040f-498f-b40c-713ee06a51dd"]
sources: [{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L162"}, {"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L214-258"}]
tags: ["cli", "dry-run"]
---

# A dry run is the real path with the write cut off

## Explanation

`notes --check` runs every check the write runs, pre-flight included (taken slug, missing `updates` note, two concepts on one note), then prints the paths and returns before the write loop. A separate validator would drift: it could pass a payload the write rejects. The printed paths also help review: an existing path means an update, not a new note.

## Why it came up

The skill needed to check concepts before review, and `notes` always wrote.
