---
title: "Append only what is missing, and a rerun changes nothing"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "The update path in `notes`: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev appends without the membership check; a rerun duplicates sessions and sources, `recurred` fires falsely, and notes are cleaned by hand.", "grade": 2}, "centrality": {"reason": "Opens the section on safe reruns.", "grade": 2}, "level": {"reason": "Dedup merge for a rerunnable update is mid-level", "grade": 1}}
session_ids: ["ab791f4a-3336-4b30-b1cf-3b5673dfb643"]
sources: [{"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L286"}, {"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L295-312"}]
tags: ["idempotency"]
---

# Append only what is missing, and a rerun changes nothing

## Explanation

The update writer merges with `[*sessions, *(s for s in concept.session_ids if s not in sessions)]`, and the same for `sources`. Processing a session twice rewrites the file with identical lists: the write is idempotent. `Source` is a Pydantic model, so `==` compares fields and a repeated ref counts as a duplicate. Only the lists are protected; reworded prose replaces the old prose.

## Why it came up

Quiz on what a duplicate update does to a note.

## Misconception

Pointed at the branch that picks the update path; the merge lines decide what the note holds.
