---
title: "Find candidates loosely so the strict validator can reject them"
kind: "concept"
category: "Validating LLM output"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`code refs`: 1 of 15.", "grade": 1}, "gap_cost": {"reason": "An opening cites `HEAD:learning_curve/code.py:L5`; the strict scan never sees it, `code refs` exits 0, and the reader meets a dead ref; fixed by loosening one regex and rerunning.", "grade": 2}, "centrality": {"reason": "Opens the code-refs section: the check is only as good as what the scan hands it.", "grade": 2}, "level": {"reason": "Letting a scanner over-match so the validator rejects near-misses is learned shipping validation code.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "47ef354:learning_curve/code.py:L77-90"}, {"kind": "code", "ref": "47ef354:tests/test_code.py:L95-100"}, {"kind": "commit", "ref": "04be274"}, {"kind": "commit", "ref": "5ffe4b4"}]
tags: ["regex", "fail-loud"]
---

# Find candidates loosely so the strict validator can reject them

## Explanation

`code refs` scans prose with `_REF_CANDIDATE`, a pattern looser than the code-ref rule: any word, a path, `L` and digits, with a dangling `-` kept. A short SHA, `L0`, `HEAD` or `L20-` then reaches `Source`, which rejects it with an error. Scanning with the strict pattern would skip them silently, and a broken ref would pass the check. Rule: the finder over-matches, the validator decides.

## Why it came up

`code refs` must catch every malformed ref in an opening, not only check the well-formed ones.
