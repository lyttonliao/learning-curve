---
title: "Store only explicit picks as overrides; every other item follows the default"
kind: "concept"
category: "Code design"
part: "project"
importance: 6
rubric: {"usage": {"reason": "`course list`, `course check`, `course uncheck`: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev stores every note's checked state; a level change stops moving notes and new notes need a pick, so `selection.json` needs a migration.", "grade": 2}, "centrality": {"reason": "A detail inside the section on choosing course material.", "grade": 1}, "level": {"reason": "A default with overrides is a config pattern learned on the job.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L39-56"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L87-88"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L93-109"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L250-269"}, {"kind": "commit", "ref": "97f1626"}, {"kind": "commit", "ref": "f27c914"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0089-store-the-reader-s-note-picks-as-overrides-of-the-level-defa.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0089-store-the-reader-s-note-picks-as-overrides-of-the-level-defa.md:L17-18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0089-store-the-reader-s-note-picks-as-overrides-of-the-level-defa.md:L27"}]
tags: ["selection"]
---

# Store only explicit picks as overrides; every other item follows the default

## Explanation

`course list` checks a note when its level is at or above the reader's. `selection.json` holds `checked` and `unchecked` slugs; a slug in either beats that default, and a note in neither follows it, so a new note needs no pick. Storing only overrides keeps the default live: change the level and every unpicked note moves. `pick` adds a slug to one list and removes it from the other, so the lists never contradict.

## Why it came up

`outline` applies the reader's picks over the level default, and `check`/`uncheck` record them so a slug is never in both lists.
