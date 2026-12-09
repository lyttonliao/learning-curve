---
title: "Catch at each step only the failures that step can raise"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "Only `notes` has the pre-flight and write loops: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev swaps the clauses; a dropped-section update prints a traceback instead of `note_conflict`, fixed in two lines once seen.", "grade": 1}, "centrality": {"reason": "A detail inside the section on error handling.", "grade": 1}, "level": {"reason": "Catching only the exceptions a step can raise is mid-level error handling.", "grade": 1}}
session_ids: ["f7710491-3143-44c8-b144-6ad569bbbbbd"]
sources: [{"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L325"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L379"}]
tags: ["python", "errors"]
---

# Catch at each step only the failures that step can raise

## Explanation

Pre-flight in `notes` catches `(OSError, ValueError)`: a taken slug (`FileExistsError`), a missing note (`FileNotFoundError`), a dropped section (`ValueError`). The write loop catches only `OSError`, since only disk and permission failures remain once every plan passed. A `ValueError` there would mean the note changed after pre-flight, a race, so it crashes on purpose rather than hiding it.

## Why it came up

The narrow and broad `except` clauses were typed on the wrong lines, then a quiz on why they differ.
