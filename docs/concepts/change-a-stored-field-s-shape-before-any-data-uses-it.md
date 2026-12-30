---
title: "Rename a stored field before any data uses it; after that, every record needs a migration"
kind: "tradeoff"
category: "Code design"
part: "fundamentals"
importance: 15
rubric: {"usage": {"reason": "`notes` writes and reads the frontmatter, `course list` and `code drift` read it, and `pytest` covers it: 4 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev adds a required field after notes exist; every stored note fails to read until migrated or re-extracted.", "grade": 3}, "centrality": {"reason": "A chapter on evolving stored data is built on it.", "grade": 3}, "level": {"reason": "Changing stored schema before data exists avoids migration; mid-level", "grade": 1}}
session_ids: ["562f8231-d95b-4653-aad7-25d755f162a8"]
sources: [{"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L106"}, {"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L173"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L152-158"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L178"}]
tags: ["schema", "migration"]
---

# Rename a stored field before any data uses it; after that, every record needs a migration

## Explanation

Renaming the rubric key `core` to `foundational` was free because no notes existed yet. Once a note's frontmatter holds `"core"`, the rename needs a migration of every note, or validating them fails. The same reasoning put the required `part` field in before batch 1: adding it after would mean extracting every session again.

## Why it came up

Refactoring the rubric for the new direction before any note was written.
