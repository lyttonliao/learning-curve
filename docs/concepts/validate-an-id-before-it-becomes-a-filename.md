---
title: "Validate an id before it becomes a filename"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 12
rubric: {"usage": {"reason": "Only `course session-end` builds a path from the id: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Without the check, a crafted `session_id` like `../../x` writes outside `.course/`, a path-traversal hole that may overwrite files silently.", "grade": 3}, "centrality": {"reason": "Core of writing files safely: untrusted input never becomes a path unchecked.", "grade": 3}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L158"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L299"}]
tags: ["security", "hooks"]
---

# Validate an id before it becomes a filename

## Explanation

The hook's stdin is untrusted, and `session_id` becomes `.course/transcripts/<session_id>.jsonl`. `session_end` checks `_SESSION_ID.fullmatch(session_id)` (`[\w-]+`) and raises before any write, so `../evil` or `a/b` cannot escape the directory. Tests try `../evil`, `a/b`, an empty string and one with a space.

## Why it came up

Writing `session_end`.
