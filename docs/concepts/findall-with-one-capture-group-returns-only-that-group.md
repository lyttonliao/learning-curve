---
title: "`findall` with one capture group returns only that group"
kind: "concept"
category: "Regular expressions"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`markers` feeds the citation check in `validate`, `adr` and `notes`: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev expects whole matches and compares `'L2 user: '` to ints; every ref fails on the first run, fixed in one line.", "grade": 1}, "centrality": {"reason": "A detail inside the section on capture groups.", "grade": 1}, "level": {"reason": "findall returns only the capture group; regex API gotcha.", "grade": 1}}
session_ids: ["9d1f23e0-66b4-4381-b83c-1a23d1541030"]
sources: [{"kind": "transcript", "ref": "9d1f23e0-66b4-4381-b83c-1a23d1541030:L120-145"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L16-17"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L68-70"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L109-111"}]
tags: ["regex"]
---

# `findall` with one capture group returns only that group

## Explanation

`_MARKER = re.compile(r"(?:^|\n\n)L(\d+) (?:user|assistant): ")` has one capture group, so `findall` returns just its text: `['2', '5']`, not whole matches, hence `int(n)`. The non-capturing groups are context: they must match and consume text around the number, so `L3 is not an entry` inside a message is rejected, but they are left out of the result. With two or more groups, `findall` returns tuples.

## Why it came up

The dev asked what `_MARKER.findall` returns on the test text.
