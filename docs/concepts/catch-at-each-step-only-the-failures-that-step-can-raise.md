---
title: "Catch at each step only the failures that step can raise"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "Only `notes` has the pre-flight and write loops: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev swaps the clauses; a dropped-section update prints a traceback instead of `note_conflict`, fixed in two lines once seen.", "grade": 1}, "centrality": {"reason": "A detail inside the section on error handling.", "grade": 1}, "level": {"reason": "Catching only the exceptions a step can raise is mid-level error handling.", "grade": 1}}
session_ids: ["f7710491-3143-44c8-b144-6ad569bbbbbd"]
sources: [{"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L325"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L379"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L218-229"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L272-286"}, {"kind": "code", "ref": "6c3f50b:learning_curve/notes.py:L50-55"}, {"kind": "code", "ref": "6c3f50b:learning_curve/notes.py:L67-75"}, {"kind": "commit", "ref": "9ebd6a9"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L47-55"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L74-80"}]
tags: ["python", "errors"]
---

# Catch at each step only the failures that step can raise

## Explanation

Pre-flight in `notes` catches `(OSError, ValueError)`: a taken slug (`FileExistsError`), a missing note (`FileNotFoundError`), an update that would change the note's category or part (`ValueError`). The write loop catches the same pair but sorts it: `FileExistsError`, `FileNotFoundError` or `ValueError` there means the note changed after pre-flight, a race, reported as `note_conflict`; any other `OSError` is a disk or permission failure, `io_error`. Both name the notes already written.

## Why it came up

The narrow and broad `except` clauses were typed on the wrong lines, then a quiz on why they differ.
