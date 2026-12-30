---
title: "SessionEnd hooks share a 1.5 s budget that a plugin `timeout` cannot raise"
kind: "concept"
category: "Hooks and plugins"
part: "tools"
importance: 6
rubric: {"usage": {"reason": "`course session-end`, the hook: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev adds slow work such as an LLM call to the hook; it is cut off at exit and sessions go unqueued until someone reads the log, then are queued by hand.", "grade": 2}, "centrality": {"reason": "Opens the section on what a SessionEnd hook may do.", "grade": 2}, "level": {"reason": "A platform limit experience does not teach; found in the hooks reference.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L1-14"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L194-214"}, {"kind": "commit", "ref": "b59e0d6"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md:L17"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md:L26"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L3-10"}]
tags: ["hooks"]
---

# SessionEnd hooks share a 1.5 s budget that a plugin `timeout` cannot raise

## Explanation

Claude Code gives all SessionEnd hooks together about 1.5 s while the session exits. A plugin hook's `timeout` field does not raise that budget, so the `"timeout": 10` this hook once had promised time it never got, and it was dropped. A SessionEnd hook can only do fast, local work: this one copies a file and appends one queue line, about 0.1 s warm. Slow work, such as extraction, belongs in a command the user runs later.

## Why it came up

`hooks.json` registers `course session-end` as the SessionEnd hook with no `timeout`; the commit that dropped it cites the shared budget and the hook's 0.1 s run time.
