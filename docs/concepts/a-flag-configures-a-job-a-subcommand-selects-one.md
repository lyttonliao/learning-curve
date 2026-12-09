---
title: "A flag configures a job; a subcommand selects one"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 5
rubric: {"usage": {"reason": "Every CLI parses arguments and dispatches; `course` has subcommands: 8 of 9.", "grade": 3}, "gap_cost": {"reason": "Dev adds a job as a flag; an invalid combination is silently accepted and one input ignored, found when output looks wrong, fixed by a subcommand.", "grade": 1}, "centrality": {"reason": "opens CLI structure", "grade": 2}, "level": {"reason": "Flag vs subcommand is basic CLI vocabulary.", "grade": 0}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L424-450"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L455-476"}]
tags: ["cli", "argparse"]
---

# A flag configures a job; a subcommand selects one

## Explanation

`main` is the CLI's entry point: it parses arguments and dispatches to the behavior they select. Server flags like `--port 8000 --reload` configure one job; a subcommand picks a different job, like `git commit` versus `git push`. `--schema` is a flag acting like a subcommand, which is why `validate --schema payload.json` silently ignores the file. Subcommands (`add_subparsers`) give each job its own arguments.

## Why it came up

The dev compared `validate`'s flags to a server's root application class.

## Misconception

Thought `validate` controls many subcommands, like a server's root application class; it has one flag, and a Python CLI has an entry-point function, not a root class.
