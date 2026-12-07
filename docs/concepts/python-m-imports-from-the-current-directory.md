---
title: "`python -m` imports from the current directory"
kind: "debug"
category: "Python tooling"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "The hook command runs `python -m` from the session's directory: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "A test run from the repo passes while the real hook fails on import; the false pass hides the bug until a real session is lost.", "grade": 2}, "centrality": {"reason": "sys.path detail that makes a test falsely pass", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L598"}]
tags: ["python", "testing"]
---

# `python -m` imports from the current directory

## Explanation

A "bad plugin root" test of the hook passed because it ran from the repo directory: `python -m` puts the current directory on `sys.path`, so the package imported anyway and the test proved nothing. Rerun such tests from a neutral directory.

## Why it came up

Testing hook failure logging.
