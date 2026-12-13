---
title: "Resolve a conflict when the information to resolve it exists"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 4
rubric: {"usage": {"reason": "`notes` resolves it at write time: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev sets `updates` at extraction; the check fails on a note that does not exist yet, or a duplicate note is written, merged by hand.", "grade": 2}, "centrality": {"reason": "A detail inside the section on keeping notes unique.", "grade": 1}, "level": {"reason": "Defer conflict resolution until the needed state exists in a batch pipeline; system-level ordering.", "grade": 2}}
session_ids: ["4c397b59-1599-4c59-a9a0-25bdc88630ac"]
sources: [{"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L391"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L395-401"}]
tags: ["batch", "dedup"]
---

# Resolve a conflict when the information to resolve it exists

## Explanation

Batch review extracts every session first, then writes per session in queue order. Session 7 cannot set `updates` on a note session 3 only staged. So it reuses the title and category; at write time session 3's note exists, session 7's check returns `already exists`, the skill sets `updates`, and a `would drop its Misconception` error makes it copy session 3's misconception before the write passes.

## Why it came up

Rewriting the skill for batch review, then a quiz on a concept two sessions in one batch both explain.

## Misconception

Thought session 7's write succeeds as staged because the note is written only after session 7 is processed; writes run per session, so session 3's note exists first and session 7 needs `updates` plus the misconception.
