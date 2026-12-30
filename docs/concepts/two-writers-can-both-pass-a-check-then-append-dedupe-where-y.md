---
title: "Two writers can both pass a check-then-append; dedupe where you read"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "`course session-end` makes the race and `course queue` reads through `pending`: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev trusts the queued check to prevent duplicates; a session is extracted twice and its notes are doubled in review, undone by hand.", "grade": 2}, "centrality": {"reason": "Opens the section on concurrent writers to one file.", "grade": 2}, "level": {"reason": "A race between concurrent writers is a failure mode learned owning a system.", "grade": 2}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L170-180"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L207-214"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L99-104"}, {"kind": "commit", "ref": "971437d"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md:L17"}, {"kind": "commit", "ref": "d5cc69e"}]
tags: ["concurrency", "queue"]
---

# Two writers can both pass a check-then-append; dedupe where you read

## Explanation

`session_end` reads the queue, finds no entry for the session, then appends one. Two SessionEnd hooks running at once can both read before either writes, so both append: 3 of 18 live entries were doubled. Nothing locks the queue, so `pending` tolerates the race on read: `dict.fromkeys(ids)` drops repeats and keeps first-seen order, which a `set` would not. Without a lock, every reader of the file must tolerate repeats.

## Why it came up

Concurrent hooks doubled live queue entries, and `pending` now lists a session queued twice once.
