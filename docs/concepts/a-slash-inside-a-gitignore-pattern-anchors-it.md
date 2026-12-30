---
title: "A slash inside a `.gitignore` pattern anchors it"
kind: "concept"
category: "Git"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "`course init` writes the rule: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev puts the anchored pattern in the root file; per-machine state shows up in `git status` and gets committed, then removed from history.", "grade": 2}, "centrality": {"reason": "A Git detail.", "grade": 1}, "level": {"reason": "gitignore anchoring rules for slashes are a tool gotcha.", "grade": 1}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L1371"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L1408"}, {"kind": "code", "ref": "6c3f50b:.course/.gitignore:L1-4"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L31-33"}, {"kind": "commit", "ref": "4fd97cb"}]
tags: ["git"]
---

# A slash inside a `.gitignore` pattern anchors it

## Explanation

A pattern with a slash at the start or in the middle matches only relative to the folder holding that `.gitignore`. `staged/queue.jsonl` in the root file does not match `.course/staged/queue.jsonl`; `**/staged/queue.jsonl` does, and `queue.jsonl` with no slash matches at any depth. `course init` writes the rule into `.course/.gitignore`, next to the files it covers.

## Why it came up

Quiz after `course init` started ignoring the queue.
