---
title: "Find candidates loosely so the strict validator can reject them"
kind: "concept"
category: "Validating LLM output"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`code refs`: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "An opening cites `HEAD:learning_curve/code.py:L5`; the strict scan never sees it, `code refs` exits 0, and the reader meets a dead ref; fixed by loosening one regex and rerunning.", "grade": 2}, "centrality": {"reason": "Opens the code-refs section: the check is only as good as what the scan hands it.", "grade": 2}, "level": {"reason": "Letting a scanner over-match so the validator rejects near-misses is learned shipping validation code.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "04be274"}, {"kind": "commit", "ref": "5ffe4b4"}, {"kind": "commit", "ref": "2fdae72"}, {"kind": "commit", "ref": "74117d4"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L152-174"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L106-111"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L114-129"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L132-134"}]
tags: ["regex", "fail-loud"]
---

# Find candidates loosely so the strict validator can reject them

## Explanation

`code refs` scans prose with `_REF_CANDIDATE`, far looser than the code-ref rule: every token ending in `:L<n>` is a candidate, a whole backtick span included, except a full transcript ref. A short SHA, `L0`, `HEAD`, `L20-` or a zsh-mangled ref whose SHA was eaten then reaches `Source`, which rejects it with an error. Scanning with the strict pattern would skip them silently, and a broken ref would pass the check. Rule: the finder over-matches, the validator decides.

## Why it came up

`code refs` must catch every malformed ref in an opening, not only check the well-formed ones.
