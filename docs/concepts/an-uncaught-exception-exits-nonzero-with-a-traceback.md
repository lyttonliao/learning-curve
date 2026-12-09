---
title: "An uncaught exception exits nonzero with a traceback"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Every CLI entry point can raise past its handlers: 8 of 9.", "grade": 3}, "gap_cost": {"reason": "An unexpected error prints a traceback instead of JSON; Claude cannot parse it, seen on the first such failure and fixed by handling that error.", "grade": 1}, "centrality": {"reason": "A detail inside exit codes.", "grade": 1}, "level": {"reason": "An uncaught exception crashes with a traceback and nonzero exit; beginner knowledge.", "grade": 0}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L790-801"}]
tags: ["cli", "errors"]
---

# An uncaught exception exits nonzero with a traceback

## Explanation

An exception `main` does not catch propagates out, the program crashes with a traceback, and the interpreter exits with code 1. It does not return 0, and the success `print(path)` is never reached; a direct call from a test raises. So a `TypeError` in `render` gives a stack trace instead of the JSON errors the CLI promises.

## Why it came up

Quiz on the `writes nothing` test of the ADR CLI.

## Misconception

Thought an exception other than `OSError` would make `main` return 0; it propagates and the process exits 1 with a traceback.
