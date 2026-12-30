---
title: "git pairs a rename only when the diff sees both paths"
kind: "concept"
category: "Git"
part: "tools"
importance: 6
rubric: {"usage": {"reason": "`code drift`, plus `pytest`: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "A cited file moves; drift shows it deleted, review retires a lesson whose code still exists, and the note must be restored by hand.", "grade": 2}, "centrality": {"reason": "A detail inside the drift-review section.", "grade": 1}, "level": {"reason": "Rename detection as a similarity heuristic bounded by the pathspec is a git gotcha experience does not reliably teach.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "a5285dc"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L33-53"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L214-222"}, {"kind": "code", "ref": "6c3f50b:skills/drift/SKILL.md:L26"}, {"kind": "code", "ref": "6c3f50b:skills/drift/SKILL.md:L34"}]
tags: ["git-plumbing", "drift"]
---

# git pairs a rename only when the diff sees both paths

## Explanation

Git stores no renames. `--find-renames` pairs a deleted path with an added one whose content is at least 50% similar, and only among the paths the diff was asked about. A diff limited to `old.py` sees the deletion but never `new.py`, so it reports the file deleted. `diff_since` first runs `--name-status --diff-filter=R` over the whole tree to learn the new name, then diffs old and new paths together, so the report shows `rename from old.py` and only the lines that really changed.

## Why it came up

`code drift` must show a moved file's real changes; commit a5285dc states that a pathspec limited to the old path showed it as deleted, so drift review could rule its lesson gone.
