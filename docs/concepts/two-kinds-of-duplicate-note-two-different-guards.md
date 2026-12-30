---
title: "Two kinds of duplicate note, two different guards"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 8
rubric: {"usage": {"reason": "`notes` handles updates and `course done` drains sessions: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev relies on the session key alone; a concept met again in a later session becomes a second note, found when duplicates show up in the course and merged by hand.", "grade": 2}, "centrality": {"reason": "Opens the section on keeping notes unique across sessions.", "grade": 2}, "level": {"reason": "Idempotent re-run guard vs semantic dedupe are separate problems needing separate guards.", "grade": 2}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L466-471"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L761"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0056-finish-one-session-before-extracting-the-next.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0064-review-the-whole-batch-once-by-category-after-every-session.md:L26"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L184"}, {"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L94-99"}]
tags: ["dedup", "idempotency"]
---

# Two kinds of duplicate note, two different guards

## Explanation

Re-extracting the same session is stopped at the session level: every note carries `session_ids`, and `course done` drains extracted sessions from the queue. The same concept in a different session has a new session id, so no session key can catch it; the extractor sees existing slugs and sets `updates: <slug>`, which merges `session_ids` and `sources` into the note.

## Why it came up

Designing where concept notes live and how they are merged.

## Misconception

Thought the session key as an idempotency key prevents duplicate notes; it only stops a session being extracted twice.
