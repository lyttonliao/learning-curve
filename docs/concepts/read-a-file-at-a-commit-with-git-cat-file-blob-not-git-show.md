---
title: "Read a file at a commit with `git cat-file blob`, not `git show`"
kind: "concept"
category: "Git"
part: "tools"
importance: 6
rubric: {"usage": {"reason": "`blob_lines` runs in `code files`, `code refs`, `code drift`, and in `validate`, `adr` and `notes` through `code_context`, plus `pytest`: 7 of 17.", "grade": 2}, "gap_cost": {"reason": "With `git show`, a ref like `<sha>:learning_curve:L3` counts the directory listing's lines and passes; notes cite a directory, caught only if a test pins the tree case.", "grade": 2}, "centrality": {"reason": "A detail inside the code-digest section.", "grade": 1}, "level": {"reason": "Plumbing versus porcelain exit behaviour is a git gotcha experience does not reliably teach.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L19-30"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L33-38"}]
tags: ["git-plumbing", "citations"]
---

# Read a file at a commit with `git cat-file blob`, not `git show`

## Explanation

`git show <sha>:<path>` is porcelain: for a directory it prints the tree's listing and exits 0, so a caller that trusts the exit code treats a directory as a file. `git cat-file blob <sha>:<path>` is plumbing: it requires the object to be a blob and exits nonzero for a tree or a missing path. `blob_lines` runs it with `check=False` and maps a nonzero exit to None, so `line_count(sha, "d")` is None for the directory `d`, as the test asserts.

## Why it came up

`blob_lines` is the one reader of file contents at a commit for the digest and the code-ref check; the comment on it names the `git show` trap.
