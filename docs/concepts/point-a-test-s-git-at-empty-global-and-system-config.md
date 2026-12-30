---
title: "Point a test's git at empty global and system config"
kind: "concept"
category: "Testing"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "Only `pytest`: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "On a machine with signing on, every git test fails or hangs on a passphrase prompt; seen on the first run, fixed in the helper.", "grade": 1}, "centrality": {"reason": "A detail inside test isolation.", "grade": 1}, "level": {"reason": "Isolating tests from the user's tool config via environment variables is learned on the job.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "5209ea9"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L15-30"}]
tags: ["pytest", "git", "isolation"]
---

# Point a test's git at empty global and system config

## Explanation

A test that runs `git commit` inherits the developer's `~/.gitconfig` and `/etc/gitconfig`: `commit.gpgsign` can prompt or fail, and a hook or template can alter the commit. `commit_file` sets `GIT_CONFIG_GLOBAL=os.devnull` and `GIT_CONFIG_NOSYSTEM=1`, so only the test repo's own config applies, and passes `-c user.name=t -c user.email=t@example.com`, since with no global config git has no identity to commit as.

## Why it came up

Every `code` test builds a throwaway repo with `commit_file`; commit 5209ea9 states the signing, hook and template risks.
