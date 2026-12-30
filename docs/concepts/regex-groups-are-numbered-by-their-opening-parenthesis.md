---
title: "Regex groups are numbered by their opening parenthesis"
kind: "concept"
category: "Regular expressions"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "Only `adr` still reads a numbered group, when it numbers files: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev writes the optional group as capturing; every valid range is rejected as reversed, seen on the first test run and fixed by `?:`.", "grade": 1}, "centrality": {"reason": "Capture-group numbering underlies reading any regex extraction", "grade": 2}, "level": {"reason": "Regex groups are numbered by opening parenthesis; non-capturing groups; mid-level regex.", "grade": 1}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L313-344"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L156"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L166-167"}, {"kind": "code", "ref": "6c3f50b:learning_curve/adr.py:L15"}, {"kind": "code", "ref": "6c3f50b:learning_curve/adr.py:L26"}]
tags: ["regex"]
---

# Regex groups are numbered by their opening parenthesis

## Explanation

In `[\w-]+:L(\d+)(?:-(\d+))?`, `match[1]` is `"12"` and `match[2]` is `"30"` for `abc:L12-30`; `L` and `-` sit outside the groups. `(?:...)` groups without a number; the trailing `?` makes the whole group optional, so `L12` gives `match[2] = None`. A capturing `(-(\d+))?` would make group 2 `"-30"`, and the reversed check `-30 < 12` would reject every valid range.

## Why it came up

Adding capture groups for the reversed-range check and reading the regex.

## Misconception

Thought `match[1]` was `L12` and `match[2]` was `-30`; groups capture only what is inside their parentheses, so they hold `12` and `30`.
