---
title: "`re.MULTILINE` makes `^` match after every newline"
kind: "concept"
category: "Regular expressions"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`markers` feeds the citation check in `validate`, `adr` and `notes`: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev adds `MULTILINE`; quoted digest lines become valid markers, and a ref to a line inside a message passes silently.", "grade": 2}, "centrality": {"reason": "A detail inside the section on anchors and flags.", "grade": 1}, "level": {"reason": "re.MULTILINE changes ^ semantics; regex flag gotcha.", "grade": 1}}
session_ids: ["9d1f23e0-66b4-4381-b83c-1a23d1541030"]
sources: [{"kind": "transcript", "ref": "9d1f23e0-66b4-4381-b83c-1a23d1541030:L181-189"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L16-17"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L109-111"}]
tags: ["regex"]
---

# `re.MULTILINE` makes `^` match after every newline

## Explanation

Without `re.MULTILINE`, `^` matches only at the start of the string, so `_MARKER` finds entries only at the start or after a blank line. With it, `^` matches after any `\n`, so a line inside a message that begins with `L7 assistant: ` (a quoted digest line) becomes a false marker: `"L2 user: see\nL7 assistant: quoted"` gives `{2, 7}` instead of `{2}`.

## Why it came up

Quiz after the `markers` commit.

## Misconception

Guessed `MULTILINE` would let error lines become markers; it is lines inside a message that quote digest text.
