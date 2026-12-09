---
title: "`model_copy(update=...)` skips validation"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "The update path in `notes` uses it: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev misspells a key in `update=`; the merged note silently keeps the old list, found when a session is missing from a note, fixed in one line.", "grade": 2}, "centrality": {"reason": "A detail inside the section on constructing models.", "grade": 1}, "level": {"reason": "model_copy(update=) skips validation; Pydantic gotcha.", "grade": 1}}
session_ids: ["ab791f4a-3336-4b30-b1cf-3b5673dfb643"]
sources: [{"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L234"}, {"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L286"}]
tags: ["pydantic"]
---

# `model_copy(update=...)` skips validation

## Explanation

`model_validate` runs every validator; `model_copy(update={...})` runs none. The update writer needs that: the note's old `abc-123` refs passed the marker check when written, but would fail against `def-456`'s markers. The cost is that `update=` is unchecked, so a misspelled key or wrong type is accepted silently.

## Why it came up

Merging an update's lists into an existing note.
