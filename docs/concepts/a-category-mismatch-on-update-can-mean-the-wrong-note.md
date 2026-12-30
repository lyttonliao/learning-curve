---
title: "A category mismatch on update can mean the wrong note"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 9
rubric: {"usage": {"reason": "Only `notes` plans updates: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev keeps the old category silently; a wrong `updates` match merges another session's sources into an unrelated note, unseen until someone reads its citations.", "grade": 3}, "centrality": {"reason": "Opens the section on trusting the model's matches.", "grade": 2}, "level": {"reason": "Rejecting an inconsistent update instead of silently coercing it, since it may signal a wrong match.", "grade": 1}}
session_ids: ["4c397b59-1599-4c59-a9a0-25bdc88630ac"]
sources: [{"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L188"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L218-228"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L437-443"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0061-refuse-an-update-that-changes-a-note-s-category.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0061-refuse-an-update-that-changes-a-note-s-category.md:L17"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0061-refuse-an-update-that-changes-a-note-s-category.md:L26"}, {"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L102-108"}, {"kind": "code", "ref": "6c3f50b:tests/test_concept.py:L116-120"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L66"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L116"}, {"kind": "commit", "ref": "e58fc11"}]
tags: ["llm", "dedup"]
---

# A category mismatch on update can mean the wrong note

## Explanation

`plan_concept` refuses an `updates` payload whose category differs from the note's. Keeping the old category silently would give the same note, but a mismatch often means the model matched a different concept to that slug: `updates: regex-dispatch-table` with category "Error handling". Refusing makes it look again instead of merging foreign sources unseen. The slug picks the file; the category only triggers the guard.

## Why it came up

Fixing category drift on `updates`, then quizzes on what refusing buys and what an old category name does.

## Misconception

Thought an old category in an `updates` payload makes the update target a missing file and raise `OSError`; the path comes from the slug, so the file exists and the category guard raises `ValueError`.
