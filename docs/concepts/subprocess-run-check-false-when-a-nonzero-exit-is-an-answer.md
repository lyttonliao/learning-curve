---
title: "`subprocess.run(check=False)` when a nonzero exit is an answer"
kind: "concept"
category: "Building CLIs"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "Every `code` subcommand, and `validate`, `adr` and `notes` through `blob_lines`, plus `pytest`: 9 of 17.", "grade": 3}, "gap_cost": {"reason": "`check=True` in `blob_lines` turns a cited missing file into a `CalledProcessError` traceback instead of `does not exist`; seen on the first bad ref, fixed in one line.", "grade": 1}, "centrality": {"reason": "A detail inside calling external tools.", "grade": 1}, "level": {"reason": "subprocess `check` and return-code handling is learned on the job.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L25-30"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L39-46"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L86-93"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L261-270"}]
tags: ["subprocess", "error-handling"]
---

# `subprocess.run(check=False)` when a nonzero exit is an answer

## Explanation

`check=True` raises `CalledProcessError` on a nonzero exit; `check=False` leaves it in `returncode`. `blob_lines`, `repo_error` and the `--rev` lookup use `check=False`: a missing file, a non-repo or a bad rev is an expected answer they turn into None or a JSON error. `tree`, `git log` in `history` and `diff_since` use `check=True`, since their SHA was already resolved and a failure there is unexpected. `capture_output=True` keeps git's stderr out of the CLI's own output.

## Why it came up

Every `code` subcommand shells out to git, and each call decides whether git's failure is data or a crash.
