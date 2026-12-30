---
title: "Ask git for NUL-separated output when a field can hold a newline"
kind: "concept"
category: "Git"
part: "tools"
importance: 3
rubric: {"usage": {"reason": "`code history` and `code drift`, plus `pytest`: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Splitting on newlines makes each body line its own commit; the paging test fails at once, a local fix.", "grade": 1}, "centrality": {"reason": "A detail inside reading git output.", "grade": 1}, "level": {"reason": "NUL-delimited output for machine parsing (`-z`, `find -print0`) is learned scripting real tools.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L49-50"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L128-135"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L225-233"}]
tags: ["git-plumbing", "parsing"]
---

# Ask git for NUL-separated output when a field can hold a newline

## Explanation

Commit bodies span lines, and paths can contain spaces or even newlines, so splitting git's output on `\n` cuts records in the wrong place. With `-z`, git ends each record (`log`) or field (`diff --name-status`) with a NUL byte, which neither a path nor a message can contain. `history` splits `git log -z` on `\0` to get whole commits, body included; `diff_since` splits `--name-status -z` on `\0` into status, old path and new path.

## Why it came up

`code history` must keep each commit's multi-line body with its subject, and `code drift` must read rename pairs whatever the path holds.
