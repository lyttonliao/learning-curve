---
title: "Append-only JSONL adds a record without rewriting the file"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "`course session-end` appends, `course queue` and `course done` read the queue: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "The dev stores the queue as one JSON array; two sessions ending together lose one entry silently, found later and re-queued by hand.", "grade": 2}, "centrality": {"reason": "Opens the append-only logs section of writing files safely.", "grade": 2}, "level": {"reason": "JSONL and why appends avoid read-modify-write are learned on the job.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:docs/decisions/0016-jsonl-for-the-session-queue.md:L17-18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0016-jsonl-for-the-session-queue.md:L26"}]
tags: ["jsonl", "concurrency"]
---

# Append-only JSONL adds a record without rewriting the file

## Explanation

JSON Lines (JSONL) stores one JSON object per line. Adding a record is one append, so there is no read-modify-write: with one JSON array, each writer reads the file, adds its entry and rewrites it, and two sessions ending at once can each overwrite the other's entry. Separate appends do not corrupt each other's lines. Removing entries still needs a rewrite: `course done` rewrites the queue to drain it.

## Why it came up

The session queue gets one entry per ended session, written by the SessionEnd hook.
