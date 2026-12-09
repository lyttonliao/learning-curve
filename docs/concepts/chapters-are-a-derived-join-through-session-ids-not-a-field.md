---
title: "Chapters are a derived join through `session_ids`, not a field on the note"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 2
rubric: {"usage": {"reason": "Context only: chapter labelling is deferred and no entry point runs it yet.", "grade": 0}, "gap_cost": {"reason": "Dev stores the chapter on each note; relabelling rewrites every note of the session, and a missed one disagrees with the rest, a module reworked.", "grade": 2}, "centrality": {"reason": "A detail inside the section on how the course is assembled.", "grade": 1}, "level": {"reason": "Deriving a relation through a lookup map instead of denormalizing it onto records is normalization.", "grade": 1}}
session_ids: ["4c397b59-1599-4c59-a9a0-25bdc88630ac"]
sources: [{"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L145-153"}]
tags: ["normalization", "chapters"]
---

# Chapters are a derived join through `session_ids`, not a field on the note

## Explanation

The planned `chapters.json` maps session id to chapter once (`{"986bed3c": "Validation pipeline"}`); a note's chapters come from its `session_ids` through that map. Labelling a session later writes one map entry and touches no note. `course done` only removes the queue entry, so the transcript copy labelling reads stays on disk and labels can be backfilled.

## Why it came up

Quiz on whether sessions marked done can get chapter labels later.

## Misconception

Thought labelling later appends a chapter field to the notes already written; nothing is added to notes, the chapter lives once in `chapters.json`.
