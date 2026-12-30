---
title: "`requires-python` sets the floor every user must meet"
kind: "concept"
category: "Python tooling"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "Every `uv run` entry point resolves an interpreter against it: 17 of 17.", "grade": 3}, "gap_cost": {"reason": "The dev sets the floor below a feature the code uses; a user on the old Python gets an import error on first run, fixed by raising the floor.", "grade": 1}, "centrality": {"reason": "A detail inside the uv and lock files section.", "grade": 1}, "level": {"reason": "Declaring a minimum Python is learned shipping packages.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:pyproject.toml:L4"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0001-require-python-3-12-not-3-14.md:L13-18"}]
tags: ["uv", "packaging"]
---

# `requires-python` sets the floor every user must meet

## Explanation

`requires-python` in `pyproject.toml` declares the oldest interpreter the package supports; uv refuses an older one and can download a matching Python. Raising the floor makes users without that version download one; lowering it is safe only if the code uses no newer feature. This repo sets `>=3.12`: supported until October 2028 and common on user machines, while the newest feature it uses, `Self`, arrived in 3.11.

## Why it came up

`requires-python` was `>=3.14`, which every plugin user would need.
