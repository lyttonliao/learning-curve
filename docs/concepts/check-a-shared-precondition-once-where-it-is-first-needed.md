---
title: "Check a shared precondition once, where it is first needed"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Up front in `code tree`, `files`, `refs`, `drift` and `history`; lazily in `validate`, `adr` and `notes`; plus `pytest`: 9 of 17.", "grade": 3}, "gap_cost": {"reason": "Checked up front in `code_context`, a decision payload with no code refs fails on a machine without git; seen at once and fixed by moving the call.", "grade": 1}, "centrality": {"reason": "A detail inside error reporting for the code CLI.", "grade": 1}, "level": {"reason": "Lazy, memoized precondition checks are learned shipping features.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "31ed65c"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L56-80"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L253-254"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L154-168"}]
tags: ["error-handling", "lazy-evaluation"]
---

# Check a shared precondition once, where it is first needed

## Explanation

Without git, every code ref reported `does not exist`, hiding the cause. `repo_error` names it: git not found, or not a repository. `code main` calls it up front, since every subcommand reads git, and fails once. `code_context` wraps it in `functools.cache` and calls it on the first code ref, so a `notes` payload with no code refs needs no git, and one with 20 refs runs `git rev-parse` once.

## Why it came up

`code_context` serves both the `code` subcommands and the payload CLIs; commit 31ed65c states both placements and why payloads without code refs must still work without git.
