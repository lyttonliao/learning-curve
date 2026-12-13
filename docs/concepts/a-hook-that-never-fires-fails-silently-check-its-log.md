---
title: "A hook that never fires fails silently; check its log"
kind: "debug"
category: "Hooks and plugins"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "`course session-end` is the hook: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Sessions go uncaptured with no error; recovery is a hand backfill while transcripts last 30 days.", "grade": 2}, "centrality": {"reason": "A detail of verifying hooks.", "grade": 1}, "level": {"reason": "A silent non-firing job and checking its log for absence is an operational failure mode.", "grade": 2}}
session_ids: ["562f8231-d95b-4653-aad7-25d755f162a8"]
sources: [{"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L226"}, {"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L250-272"}]
tags: ["hooks", "observability"]
---

# A hook that never fires fails silently; check its log

## Explanation

No session was queued after 2026-12-03: an earlier step removed the local SessionEnd hook, and the plugin that also carried it was not installed. Nothing errored, because nothing ran. The hook log showed the last run on 12-03. Fix: restore the hook in `.claude/settings.local.json`, queue the missed sessions by hand with the same `course session-end` code, then confirm a `started (local)` line in `~/.learning-curve/hook.log` after the next session ends.

## Why it came up

Checking whether `/clear` ends a session turned up 3 uncaptured sessions.
