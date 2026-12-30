---
title: "Reading stdin blocks until EOF"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`validate`, `adr` and `notes` read stdin when given no file, and `course session-end` reads the hook JSON from stdin: 4 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev reads stdin before checking `--schema`; the schema command hangs on its first run, fixed by reordering.", "grade": 1}, "centrality": {"reason": "A detail of stdin behavior.", "grade": 1}, "level": {"reason": "stdin read blocks until EOF is beginner", "grade": 0}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L166-171"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L409-419"}, {"kind": "code", "ref": "6c3f50b:learning_curve/validate.py:L45-47"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L30"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L237"}]
tags: ["cli", "stdin"]
---

# Reading stdin blocks until EOF

## Explanation

`sys.stdin.read()` waits until stdin reaches end-of-file. In a terminal with nothing piped, stdin is the keyboard, so the call sits until Ctrl-D. `validate --schema > schemas/decision.schema.json` pipes nothing in, so the `--schema` branch returns before any read; otherwise the command would hang.

## Why it came up

Asking why `--schema` returns before reading input.

## Misconception

Thought `main(["--schema"])` would read stdin because no file path was given; the `--schema` branch returns before stdin is read.
