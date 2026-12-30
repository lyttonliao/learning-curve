---
title: "Two tools that number the same lines must share one line splitter"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`blob_lines` runs in `code files`, `code refs`, `code drift`, and in `validate`, `adr` and `notes` when a code ref is checked, plus `pytest`: 7 of 17.", "grade": 2}, "gap_cost": {"reason": "A file with a form feed gets a ref the digest showed but the check rejects; `notes --check` fails at once, and the fix is one shared helper.", "grade": 1}, "centrality": {"reason": "A detail inside the code-digest section; the section's one-path principle is carried by ADR 0091.", "grade": 1}, "level": {"reason": "That `str.splitlines` splits on form feed and Unicode separators where `bytes.splitlines` does not is a tool gotcha experience does not reliably teach.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "7532653"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L19-30"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L46-50"}]
tags: ["citations", "single-source-of-truth"]
---

# Two tools that number the same lines must share one line splitter

## Explanation

`str.splitlines` breaks on `\x0b` (vertical tab), `\x0c` (form feed), `\x1c`-`\x1e`, `\x85`, `\u2028` and `\u2029`, not only `\n` and `\r`; `bytes.splitlines` breaks only on `\n` and `\r`. If the digest numbered lines one way and the ref check counted them the other, a file with a form feed would show `L1` for a line the check calls `L2`. `blob_lines` is the one splitter both call, on bytes, and a test pins the form-feed case.

## Why it came up

`code files` prints `L<n>` lines and `code refs` checks a ref's line against a count; both must number a file the same way, so both read it through `blob_lines`.
