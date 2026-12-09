---
title: "A project opts in by running init; `.course/` ignores its transcripts"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 9
rubric: {"usage": {"reason": "`course init` writes it and `course session-end` checks it: 2 of 9.", "grade": 2}, "gap_cost": {"reason": "Without the nested ignore, a transcript holding a secret is committed and pushed; removing it needs history rewriting and key rotation.", "grade": 3}, "centrality": {"reason": "A detail of how the plugin scopes its work.", "grade": 1}, "level": {"reason": "Opt-in by a marker directory and gitignoring secret-bearing files is ordinary tool design.", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L141"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L377"}]
tags: ["git", "security"]
---

# A project opts in by running init; `.course/` ignores its transcripts

## Explanation

`session_end` returns early unless `<cwd>/.course/` exists, so only projects that ran `course init` are touched. `init` writes `.course/.gitignore` with `transcripts/`, so transcripts, which may hold secrets, never reach git, without editing the project's root `.gitignore`.

## Why it came up

Writing `init` and explaining the module.
