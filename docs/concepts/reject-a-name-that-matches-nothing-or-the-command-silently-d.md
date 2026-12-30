---
title: "Reject a name that matches nothing, or the command silently does nothing"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`course check`, `course uncheck`: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "A typo'd pick exits 0; the reader finds the note missing from the course and fixes the slug.", "grade": 1}, "centrality": {"reason": "A detail inside the section on CLI input checks.", "grade": 1}, "level": {"reason": "Failing loudly on a no-op input is learned on the job.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L93-109"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L183-191"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L241-247"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L272-275"}, {"kind": "commit", "ref": "f27c914"}]
tags: ["validation"]
---

# Reject a name that matches nothing, or the command silently does nothing

## Explanation

`course check typo` would store `typo` in `selection.json`, and since no note has that slug the pick would never apply: exit 0, no effect, and the intended note stays unpicked. `pick` compares the slugs with the notes on disk and raises `no note named typo` before writing. `done` with an unknown id is different: removing what is absent leaves the same state, so it is ignored.

## Why it came up

The commit adding `check`/`uncheck` raises on an unknown slug instead of storing it with no effect.
