---
title: "Commit bodies carry the reasons code cannot show"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 8
rubric: {"usage": {"reason": "`code history`, plus `pytest`: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "History prints subjects only; notes state rationale nobody recorded or leave it out, and every area must be re-harvested.", "grade": 2}, "centrality": {"reason": "Opens the section on where code-only lessons find their why.", "grade": 2}, "level": {"reason": "Treating commit messages as design evidence is learned maintaining a codebase.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "94edf57"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L119-135"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L225-233"}]
tags: ["git", "sources"]
---

# Commit bodies carry the reasons code cannot show

## Explanation

Code shows what was built; a commit body often says why. `a5285dc` explains that a pathspec limited to the old path showed a moved file as deleted, which no line of `diff_since` says. `history` prints each commit as `<sha> <date> <subject>`, then its body (`%b`), newest first, for every commit up to the pinned SHA that touched the area's paths. Subjects alone, as `--oneline` prints, would drop those reasons, and a code-only note would have no evidence for its rationale.

## Why it came up

`code history` feeds the harvest; its docstring says the reasons live in bodies, and the rationale rule asks for a stated reason before inferring one.
