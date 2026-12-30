---
title: "Next ADR number is highest + 1, not count + 1"
kind: "concept"
category: "Writing files safely"
part: "project"
importance: 2
rubric: {"usage": {"reason": "Only `adr` numbers files: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev uses count + 1; after a gap the writer picks a taken number and `open(\"x\")` fails on that run, fixed by switching to max.", "grade": 1}, "centrality": {"reason": "A detail of numbering files.", "grade": 1}, "level": {"reason": "Next id from max+1, not count+1, to avoid collisions after gaps.", "grade": 1}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L479-489"}, {"kind": "code", "ref": "6c3f50b:learning_curve/adr.py:L18-27"}, {"kind": "code", "ref": "6c3f50b:tests/test_adr.py:L25-27"}]
tags: ["adr"]
---

# Next ADR number is highest + 1, not count + 1

## Explanation

`next_number` returns the highest `NNNN-*.md` number plus 1 (`max(..., default=0) + 1`, since `max([])` raises). With `0001`, `0002` and `0004`, count + 1 gives 4, which collides with an existing file; highest + 1 gives 5. It is not strictly monotonic (deleting the highest file reuses its number), which is fine because ADRs are append-only and `superseded-by-NNNN` needs stable numbers.

## Why it came up

Quiz on piece 1 of the ADR writer.

## Misconception

Thought highest + 1 is needed because files can be deleted and it guarantees monotonic numbering; the reason is that count + 1 collides with an existing file after a gap.
