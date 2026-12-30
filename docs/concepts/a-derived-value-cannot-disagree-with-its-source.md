---
title: "A derived value cannot disagree with its source"
kind: "tradeoff"
category: "Code design"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`signals` is computed when `notes` writes a note: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev stores signals; a note gains a session but its stored `recurred` stays false, so quiz priority is wrong until the field is backfilled.", "grade": 2}, "centrality": {"reason": "Opens the section on derived versus stored data.", "grade": 2}, "level": {"reason": "Computing a derived value instead of caching it avoids staleness; a mid-level design habit.", "grade": 1}}
session_ids: ["7bd7994f-d30f-4140-af32-3f6b48e1c894", "ab791f4a-3336-4b30-b1cf-3b5673dfb643"]
sources: [{"kind": "transcript", "ref": "7bd7994f-d30f-4140-af32-3f6b48e1c894:L195-205"}, {"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L62-96"}, {"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L295-312"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0042-derive-learning-signals-from-extracted-fields-not-a-stored-f.md:L17"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0042-derive-learning-signals-from-extracted-fields-not-a-stored-f.md:L26"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L111"}, {"kind": "commit", "ref": "afddc26"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L186-193"}, {"kind": "commit", "ref": "63f5363"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L84-86"}, {"kind": "commit", "ref": "04fb05b"}]
tags: ["design", "data"]
---

# A derived value cannot disagree with its source

## Explanation

`signals` is a property computed from `misconception` and `session_ids`; it runs on each access, with no cache, so it always matches them. A stored field, or a `functools.cached_property`, keeps a copy that goes stale when a session is appended. A property is only as complete as the object it reads: the payload holds one session and the merge happens in the writer, so `recurred` exists only on the written note, and quiz priority must read the note.

## Why it came up

Deciding whether learning signals are a stored field, then quizzes on when a property runs and which object to read.

## Misconception

Answered that the payload's signals are fine because a property is recomputed; the payload lacks the merged sessions, so priority must read the note.
