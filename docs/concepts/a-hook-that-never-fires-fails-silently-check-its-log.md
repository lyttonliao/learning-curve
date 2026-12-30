---
title: "A hook that never fires fails silently; check its log"
kind: "debug"
category: "Hooks and plugins"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "`course session-end` is the hook: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Sessions go uncaptured with no error; recovery is a hand backfill while transcripts last 30 days.", "grade": 2}, "centrality": {"reason": "A detail of verifying hooks.", "grade": 1}, "level": {"reason": "A silent non-firing job and checking its log for absence is an operational failure mode.", "grade": 2}}
session_ids: ["562f8231-d95b-4653-aad7-25d755f162a8"]
sources: [{"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L226"}, {"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L250-272"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0018-log-hook-failures-by-redirecting-stderr-in-hooks-json.md:L13-17"}, {"kind": "code", "ref": "6c3f50b:README.md:L63"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0074-restore-the-sessionend-hook-in-settings-local-json-instead-o.md:L14"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L8"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md:L26"}]
tags: ["hooks", "observability"]
---

# A hook that never fires fails silently; check its log

## Explanation

No session was queued after 2026-12-03: an earlier step removed the local SessionEnd hook, and the plugin that also carried it was not installed. Nothing errored, because nothing ran. The hook log showed the last run on 12-03. Fix: install and enable the plugin, whose hook now captures every session, queue the missed sessions by hand with the same `course session-end` code, then confirm a `started` line in `~/.learning-curve/hook.log` after the next session ends.

## Why it came up

Checking whether `/clear` ends a session turned up 3 uncaptured sessions.
