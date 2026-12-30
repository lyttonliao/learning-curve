---
title: "`/clear` ends a session; `/compact` keeps it"
kind: "concept"
category: "Hooks and plugins"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "`course session-end` depends on when SessionEnd fires: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev assumes a long-lived session is never queued and builds capture for it, or misses that compact-only sessions are; sessions go uncaptured until backfilled.", "grade": 2}, "centrality": {"reason": "A detail of hook timing.", "grade": 1}, "level": {"reason": "Tool gotcha: /clear ends a session while /compact keeps it.", "grade": 1}}
session_ids: ["562f8231-d95b-4653-aad7-25d755f162a8"]
sources: [{"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L206-226"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L140"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L3"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L194-209"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L48-54"}]
tags: ["hooks", "claude-code"]
---

# `/clear` ends a session; `/compact` keeps it

## Explanation

`/clear` starts a new session id, so SessionEnd fires and the transcript is queued; the next SessionStart hook runs with source `clear`. `/compact` summarizes the context but keeps the same session, so SessionEnd does not fire. Only someone who compacts forever and never clears or exits leaves a session unqueued; a SessionStart hook with source `compact` could queue it.

## Why it came up

The dev worried that working in one session forever would mean SessionEnd never fires.

## Misconception

Thought `/clear`, like `/compact`, keeps the same session, so SessionEnd would not fire.
