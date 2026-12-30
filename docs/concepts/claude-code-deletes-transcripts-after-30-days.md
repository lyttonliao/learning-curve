---
title: "Claude Code deletes transcripts after 30 days"
kind: "concept"
category: "Hooks and plugins"
part: "tools"
importance: 9
rubric: {"usage": {"reason": "`course session-end` copies the transcript out of the cleanup: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Capture starts late; sessions past 30 days are deleted and their lessons can never be extracted.", "grade": 3}, "centrality": {"reason": "Opens the section on why sessions are captured at session end.", "grade": 2}, "level": {"reason": "Tool gotcha: Claude Code deletes transcripts after 30 days.", "grade": 1}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L761"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L1314-1331"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0014-copy-the-transcript-instead-of-storing-its-path.md:L13-17"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L193"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L194-206"}]
tags: ["claude-code", "transcript"]
---

# Claude Code deletes transcripts after 30 days

## Explanation

Claude Code writes every session to `~/.claude/projects/<project-path>/<session-id>.jsonl` and, at startup, deletes those older than `cleanupPeriodDays` (default 30). Copying a transcript into `.course/transcripts/` takes it out of that cleanup. A backfill on install recovers only the last 30 days; raising `cleanupPeriodDays` keeps more.

## Why it came up

The review found capture had never started while the oldest sessions neared the cutoff.
