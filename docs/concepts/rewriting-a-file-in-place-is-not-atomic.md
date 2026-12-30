---
title: "Rewriting a file in place is not atomic"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "`course done` rewrites the queue and `course check` and `course uncheck` rewrite `selection.json`: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "A crash during `done` empties the queue; pending sessions are forgotten until rebuilt from `.course/transcripts/`.", "grade": 2}, "centrality": {"reason": "Opens the section on atomic writes.", "grade": 2}, "level": {"reason": "In-place rewrite is not atomic; write-temp-then-rename; data-safety concern.", "grade": 2}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L189"}, {"kind": "code", "ref": "6c3f50b:README.md:L62"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L183-191"}]
tags: ["files"]
---

# Rewriting a file in place is not atomic

## Explanation

`done` rewrites `queue.jsonl` with `write_text`, which truncates first: a crash mid-write loses the queue. It is accepted while transcripts stay on disk; the upgrade is write-to-temp-then-rename, since a rename replaces the file in one step.

## Why it came up

Writing `done`.
