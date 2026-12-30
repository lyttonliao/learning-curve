---
title: "A hook on the exit path fails open"
kind: "concept"
category: "Hooks and plugins"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "Only `course session-end` (the hook) fails open: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "The dev lets an exception escape the hook: every exit shows an error and no session is queued until the fix; missed sessions are queued by hand.", "grade": 2}, "centrality": {"reason": "Opens the section on how a hook fails without hurting the session.", "grade": 2}, "level": {"reason": "Choosing fail open vs fail closed per call site is a failure-mode skill learned owning a system.", "grade": 2}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:docs/decisions/0015-the-sessionend-hook-fails-open.md:L17-18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0015-the-sessionend-hook-fails-open.md:L26"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L8"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L217-244"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L154-172"}, {"kind": "commit", "ref": "7c5eaaa"}, {"kind": "commit", "ref": "ad5859f"}]
tags: ["hooks", "error-handling"]
---

# A hook on the exit path fails open

## Explanation

Fail open means an error lets the work go on; fail closed means it stops the work. `session-end` runs as Claude Code exits, so it catches every exception, reports to stderr and exits 0: missing one capture is cheaper than disturbing the user's exit. The price is that failures become invisible, so the hook command in `hooks.json` appends stderr and the exit status to `~/.learning-curve/hook.log`. `init`, `queue` and `done` run when the user asks, so they fail loudly.

## Why it came up

The SessionEnd hook must never break session exit, yet its failures must be found; the hook command logs what the fail-open code swallows.
