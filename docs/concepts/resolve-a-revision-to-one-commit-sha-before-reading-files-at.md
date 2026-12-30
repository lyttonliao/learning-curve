---
title: "Resolve a revision to one commit SHA before reading files at it"
kind: "concept"
category: "Git"
part: "tools"
importance: 8
rubric: {"usage": {"reason": "`code tree`, `code files` and `code history` resolve `--rev` once: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Headers naming `HEAD` or two different SHAs within one run: refs fail the hex-SHA check, or cite code that changed; caught at `notes --check`, fixed in `main`.", "grade": 2}, "centrality": {"reason": "Opens the code-digest section: pinning to one commit is what makes a line citation stable.", "grade": 2}, "level": {"reason": "Peeling with `^{commit}` and resolving a moving ref once are learned on the job with git plumbing.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "ba4bfb7"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L261-270"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L82-85"}, {"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L24"}]
tags: ["citations"]
---

# Resolve a revision to one commit SHA before reading files at it

## Explanation

`git rev-parse --short <rev>^{commit}` turns `HEAD`, a branch or a tag into one fixed SHA, and `^{commit}` rejects a revision that names a tree, such as `HEAD:d`. The digest resolves `--rev` once and passes that SHA to every `cat-file` and header, so every `<sha>:<path>:L<n>` it prints cites the same commit, and a ref keeps pointing at the same code after `HEAD` moves.

## Why it came up

`code tree` and `code files` print headers the model cites; a citation must name a commit, not a moving name like `HEAD`.
