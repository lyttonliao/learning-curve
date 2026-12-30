---
title: "A resumed session ends twice: copy again, queue once"
kind: "concept"
category: "Hooks and plugins"
part: "project"
importance: 4
rubric: {"usage": {"reason": "`course session-end`, the hook: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev skips the copy once the id is queued; the resumed half of a session never reaches extraction, unnoticed until a lesson is missing, then re-copied while the transcript still exists.", "grade": 2}, "centrality": {"reason": "A detail inside the section on what the hook captures.", "grade": 1}, "level": {"reason": "Making a handler idempotent for repeated events is learned on the job.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L194-209"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L48-54"}, {"kind": "commit", "ref": "7c5eaaa"}]
tags: ["hooks", "idempotency"]
---

# A resumed session ends twice: copy again, queue once

## Explanation

A resumed session fires SessionEnd again when it ends, with a longer transcript under the same id. `session_end` always copies the file, so the copy holds the whole session, but appends a queue entry only if the id is not queued yet. Running the hook twice leaves one entry and the latest transcript. A test ends `s1` twice and asserts both the longer copy and one queue line.

## Why it came up

`session_end`'s docstring states the rule, and the course CLI's first commit copies the transcript and queues the session once.
