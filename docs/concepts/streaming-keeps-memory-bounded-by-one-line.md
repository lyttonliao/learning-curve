---
title: "Streaming keeps memory bounded by one line"
kind: "concept"
category: "Python language"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "`transcript` streams the transcript; `course queue` and `course done` stream the queue file: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev loads whole transcripts; a several-hundred-MB session exhausts memory and the digest must be rewritten to stream.", "grade": 2}, "centrality": {"reason": "Opens the section on bounded memory for large input.", "grade": 2}, "level": {"reason": "Streaming line by line bounds memory; mid-level I/O practice.", "grade": 1}}
session_ids: ["a58a1084-601e-4cd9-8979-d86f425c460e"]
sources: [{"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L281-286"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L45-47"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L135-136"}]
tags: ["python", "memory"]
---

# Streaming keeps memory bounded by one line

## Explanation

`for n, line in enumerate(f, start=1)` reads one line per pass and never holds the whole file; `f.read()` or `readlines()` load all of it, and parsed dicts take several times their JSON size. Memory then depends on the largest line, not the file size. This is process memory, not the model's context window. `digest` streams input but builds output as a list; a generator would stream output too.

## Why it came up

The Step 4 pre-check on streaming.

## Misconception

Thought streaming helps because it retains more context; it bounds process memory to one line, and the model's context window is not involved.
