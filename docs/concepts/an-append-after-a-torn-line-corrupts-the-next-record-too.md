---
title: "An append after a torn line corrupts the next record too"
kind: "debug"
category: "Writing files safely"
part: "fundamentals"
importance: 12
rubric: {"usage": {"reason": "`course session-end` appends; `course queue` and `course done` read: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "One killed hook leaves a torn line, the next session's entry merges into it, and that session is never extracted; nothing reports it.", "grade": 3}, "centrality": {"reason": "Opens the section on append-only logs.", "grade": 2}, "level": {"reason": "A torn append corrupting the next record and repairing the newline first is a data-safety concern.", "grade": 2}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L821"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L1002"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L211-214"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L127-145"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L134-141"}, {"kind": "commit", "ref": "88ea375"}]
tags: ["jsonl", "files"]
---

# An append after a torn line corrupts the next record too

## Explanation

If a process dies mid-append, the queue's last line has no trailing newline. The next append then joins that fragment, so a second, valid record becomes unparseable and that session is lost too. `session_end` checks for the trailing newline and writes one first; the readers skip a malformed line instead of crashing.

## Why it came up

Fixing the queue bugs from the review; the new test caught the second loss.
