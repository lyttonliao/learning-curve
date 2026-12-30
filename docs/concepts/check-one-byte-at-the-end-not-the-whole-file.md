---
title: "Check one byte at the end, not the whole file"
kind: "concept"
category: "Python language"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "`course session-end` runs the check: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "The hook reads a growing queue on every session end; it slows over months until it nears the hook timeout, fixed in one function.", "grade": 2}, "centrality": {"reason": "A detail inside the section on file I/O.", "grade": 1}, "level": {"reason": "Seek to read one byte instead of reading a growing file is a mid-level efficiency habit.", "grade": 1}}
session_ids: ["03bfbabe-f272-4cb9-9092-6cc7411f5dd5"]
sources: [{"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L12-69"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L163"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L212"}]
tags: ["files", "performance"]
---

# Check one byte at the end, not the whole file

## Explanation

`session_end` called `read_bytes()` on the whole queue to learn one thing: whether its last byte is `\n`. That is O(file size) for a 1-byte question, and the queue only grows, so every session end gets slower. Seek instead: `f.seek(-1, os.SEEK_END); torn = f.read(1) != b"\n"`, opened in binary mode, after checking the file is not empty.

## Why it came up

Quiz on the cost of the torn-line check.

## Misconception

Thought `read_bytes()` read the session; it reads the queue file, to check one byte.
