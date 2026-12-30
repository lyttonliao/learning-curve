---
title: "Validate an id before it becomes a filename"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 15
rubric: {"usage": {"reason": "`course session-end` and `notes` build a path from the id, `notes` also from the slug: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Without the check, a crafted `session_id` like `../../x` writes outside `.course/`, a path-traversal hole that may overwrite files silently.", "grade": 3}, "centrality": {"reason": "Core of writing files safely: untrusted input never becomes a path unchecked.", "grade": 3}, "level": {"reason": "Validate an untrusted id before using it in a path to block traversal; mid-level security.", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722", "ab791f4a-3336-4b30-b1cf-3b5673dfb643", "f7710491-3143-44c8-b144-6ad569bbbbbd"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L158"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L299"}, {"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L138-153"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L136"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L17"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L184"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L261-262"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L18"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L116-124"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L47-50"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L62-68"}, {"kind": "commit", "ref": "de67b65"}]
tags: ["security", "hooks"]
---

# Validate an id before it becomes a filename

## Explanation

The hook's stdin is untrusted, and `session_id` becomes `.course/transcripts/<session_id>.jsonl`. `transcript_path` checks `_SESSION_ID.fullmatch(session_id)` (`[\w-]+`) and raises before any read or write, so `../evil` or `a/b` cannot escape; `session_end` and `notes --session` share it. The LLM's `updates` slug also becomes a path, so `Slug` allows only `^[a-z0-9]+(?:-[a-z0-9]+)*$`: words joined by single hyphens, exactly what `slugify` outputs; `../secrets` fails.

## Why it came up

Validating the hook's input, later the `updates` slug the LLM writes, then `notes --session` building a transcript path.
