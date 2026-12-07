---
title: "Validate an id before it becomes a filename"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 15
rubric: {"usage": {"reason": "`course session-end` builds a path from the id and `notes` from the slug: 2 of 9.", "grade": 2}, "gap_cost": {"reason": "Without the check, a crafted `session_id` like `../../x` writes outside `.course/`, a path-traversal hole that may overwrite files silently.", "grade": 3}, "centrality": {"reason": "Core of writing files safely: untrusted input never becomes a path unchecked.", "grade": 3}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722", "ab791f4a-3336-4b30-b1cf-3b5673dfb643"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L158"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L299"}, {"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L138-153"}]
tags: ["security", "hooks"]
---

# Validate an id before it becomes a filename

## Explanation

The hook's stdin is untrusted, and `session_id` becomes `.course/transcripts/<session_id>.jsonl`. `session_end` checks `_SESSION_ID.fullmatch(session_id)` (`[\w-]+`) and raises before any write, so `../evil` or `a/b` cannot escape. The LLM's `updates` slug also becomes a path, so `Slug` allows only `^[a-z0-9]+(?:-[a-z0-9]+)*$`: words joined by single hyphens, exactly what `slugify` outputs; `../secrets` fails.

## Why it came up

Validating the hook's input, and later the `updates` slug the LLM writes.
