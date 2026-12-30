---
title: "An uncaught exception exits nonzero with a traceback"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Every CLI entry point but `course session-end`, which catches everything, can raise past its handlers: 15 of 17.", "grade": 3}, "gap_cost": {"reason": "An unexpected error prints a traceback instead of JSON; Claude cannot parse it, seen on the first such failure and fixed by handling that error.", "grade": 1}, "centrality": {"reason": "A detail inside exit codes.", "grade": 1}, "level": {"reason": "An uncaught exception crashes with a traceback and nonzero exit; beginner knowledge.", "grade": 0}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L790-801"}, {"kind": "commit", "ref": "53ced65"}, {"kind": "commit", "ref": "31ed65c"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L56-64"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L74-76"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L170-179"}, {"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L46-48"}, {"kind": "commit", "ref": "c395a22"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L245-251"}, {"kind": "commit", "ref": "ad5859f"}]
tags: ["cli", "errors"]
---

# An uncaught exception exits nonzero with a traceback

## Explanation

An exception `main` does not catch propagates out, the program crashes with a traceback, and the interpreter exits with code 1. It does not return 0, and the success `print(path)` is never reached; a direct call from a test raises. So a `TypeError` in `render` gives a stack trace instead of the JSON errors the CLI promises.

## Why it came up

Quiz on the `writes nothing` test of the ADR CLI.

## Misconception

Thought an exception other than `OSError` would make `main` return 0; it propagates and the process exits 1 with a traceback.
