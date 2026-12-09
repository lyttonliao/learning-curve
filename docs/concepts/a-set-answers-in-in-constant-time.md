---
title: "A set answers `in` in constant time"
kind: "concept"
category: "Python language"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "The citation check runs in `validate`, `adr` and `notes`: 3 of 9.", "grade": 2}, "gap_cost": {"reason": "Dev returns a list; checks slow on long digests, unnoticed at this size, fixed in one line.", "grade": 1}, "centrality": {"reason": "A footnote: AI picks the right container unaided.", "grade": 0}, "level": {"reason": "Set membership is O(1) vs list O(n); first-course data structures.", "grade": 0}}
session_ids: ["9d1f23e0-66b4-4381-b83c-1a23d1541030"]
sources: [{"kind": "transcript", "ref": "9d1f23e0-66b4-4381-b83c-1a23d1541030:L181-189"}]
tags: ["python", "performance"]
---

# A set answers `in` in constant time

## Explanation

`markers` returns `set[int]` because the validator asks `n in valid` for every cited line. A set hashes `n` and checks one bucket, O(1); a list scans its elements, O(n). With about 300 entries and 17 notes citing several refs each, a list walks up to 300 items per check. Removing duplicates is a side effect; the line numbers were unique anyway.

## Why it came up

Quiz on why `markers` returns a set.

## Misconception

Thought the set was for removing duplicate lines; it is for fast membership tests.
