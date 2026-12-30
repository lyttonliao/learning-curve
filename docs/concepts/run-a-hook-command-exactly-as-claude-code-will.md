---
title: "Run a hook command exactly as Claude Code will"
kind: "concept"
category: "Hooks and plugins"
part: "tools"
importance: 10
rubric: {"usage": {"reason": "Exercises `course init` and `course session-end`: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Testing only the Python function misses typos in the command string; the real hook fails silently on every session end until noticed.", "grade": 2}, "centrality": {"reason": "Core of hook work: reproduce the real invocation and check effects, not exit 0", "grade": 3}, "level": {"reason": "Reproduce runtime invocation to test a hook is mid-level", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L466-472"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L517"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L8"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L144-172"}]
tags: ["hooks", "testing"]
---

# Run a hook command exactly as Claude Code will

## Explanation

Extract the command string from `hooks.json` and run it with `sh -c` from a different directory, with `CLAUDE_PLUGIN_ROOT` exported and fake JSON (`session_id`, `transcript_path`, `cwd`) on stdin. Then check files: the transcript copied, one queue line, the opted-out directory untouched. A fail-open hook exits 0 even when it fails, so exit 0 proves nothing.

## Why it came up

The Step 3 acceptance run.
