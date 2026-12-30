---
title: "Each list item validates on its own, and every item's errors are collected"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 3
rubric: {"usage": {"reason": "`Source` lists validate in `notes`; `validate` and `adr` validate one source through the same chain: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev orders the marker check before the format check; a malformed ref crashes with `ValueError` from `int` instead of a field error, fixed by reordering.", "grade": 1}, "centrality": {"reason": "A detail inside validator ordering.", "grade": 1}, "level": {"reason": "Pydantic validates list items independently and collects errors; tool behavior.", "grade": 1}}
session_ids: ["e695e8d2-658f-462a-aa15-2109d7e5a255"]
sources: [{"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L152-178"}, {"kind": "code", "ref": "6c3f50b:learning_curve/notes.py:L36"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L55-81"}]
tags: ["pydantic", "validation"]
---

# Each list item validates on its own, and every item's errors are collected

## Explanation

Pydantic validates `sources[0]` and `sources[1]` independently and returns all their errors in one `ValidationError`, at locs `("sources", 0)` and `("sources", 1)`. Within one item, after-validators run in order and the first `raise` stops that item's chain: a ref `abc-123:Lx` fails `check_ref_matches_kind`, so `check_ref_is_entry_marker` never calls `int("x")` on it. So the skill sees every bad item at once.

## Why it came up

Quiz on which source the marker check runs on when one ref is malformed.
