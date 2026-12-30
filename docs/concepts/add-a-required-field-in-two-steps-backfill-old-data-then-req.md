---
title: "Add a required field in two steps: backfill old data, then require it (expand, then contract)"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "`read_front` runs in `notes` updates, `code drift`, `course list` and pytest: 4 of 17.", "grade": 2}, "gap_cost": {"reason": "Requiring `level` before the backfill makes `course list` and `code drift` crash on every old note until all are rewritten; seen on the first run, undone by reverting.", "grade": 2}, "centrality": {"reason": "Opens the section on evolving data that is already stored.", "grade": 2}, "level": {"reason": "Expand/contract migration is learned owning a system with stored data.", "grade": 2}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L42-56"}, {"kind": "code", "ref": "6c3f50b:tests/test_concept.py:L136-144"}, {"kind": "commit", "ref": "9e56dd1"}, {"kind": "commit", "ref": "a31abf3"}]
tags: ["migration"]
---

# Add a required field in two steps: backfill old data, then require it (expand, then contract)

## Explanation

Adding a required field to data already on disk takes two steps, expand then contract. Expand: writers emit `level` and the old notes are backfilled. Contract: only then does `read_front` validate the rubric with `level` required, so a note without it fails to load. Requiring it first would make each of the 143 existing notes raise `ValidationError` in `course list` until the backfill ran. Database migrations follow the same order: add a nullable column, backfill, then set NOT NULL.

## Why it came up

The commit making `read_front` require `rubric.level` calls itself the contract step after the 143-note backfill, and a test checks that a note without `level` fails to load.
