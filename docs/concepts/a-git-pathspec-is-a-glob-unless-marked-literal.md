---
title: "A git pathspec is a glob unless marked `:(literal)`"
kind: "concept"
category: "Git"
part: "tools"
importance: 6
rubric: {"usage": {"reason": "`code drift` and `code history`, plus `pytest`: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "A note citing `app/[id].tsx` gets a drift diff that includes `app/i.tsx`; the model rules on code the note never cited, found by reading the report, fixed in one place.", "grade": 2}, "centrality": {"reason": "A detail inside the drift-review section.", "grade": 1}, "level": {"reason": "That git globs paths after `--` and has pathspec magic is a tool gotcha experience does not reliably teach.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "8499bd0"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L52-53"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L128-130"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L204-211"}]
tags: ["git-plumbing", "drift"]
---

# A git pathspec is a glob unless marked `:(literal)`

## Explanation

Git reads each path after `--` as a pathspec, and pathspecs glob: `app/[id].tsx` also matches `app/i.tsx` and `app/d.tsx`, since the brackets are a character class. Route files in Next.js use such names. The magic prefix `:(literal)` turns globbing off for that path, and `top` resolves it from the repo root, not the current directory. `diff_since` and `history` pass every path as `:(top,literal)<path>`; a test commits `app/i.py` next to `app/[id].py` and asserts the other file stays out of the diff.

## Why it came up

`code drift` diffs exactly the cited file and `code history` lists commits for exactly the area's paths; commit 8499bd0 states the `[id].tsx` case.
