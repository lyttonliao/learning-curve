---
title: "Braces without a colon build a set, not a dict"
kind: "debug"
category: "Python language"
part: "fundamentals"
importance: 1
rubric: {"usage": {"reason": "`read_front` runs when `notes` updates a note: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "The reader raises `TypeError` on its first run, fixed in one line.", "grade": 1}, "centrality": {"reason": "A footnote: syntax AI gets right unaided.", "grade": 0}, "level": {"reason": "Set vs dict comprehension syntax is beginner Python.", "grade": 0}}
session_ids: ["ab791f4a-3336-4b30-b1cf-3b5673dfb643"]
sources: [{"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L182-234"}]
tags: ["python"]
---

# Braces without a colon build a set, not a dict

## Explanation

`{line.split(": ", 1) for line in lines}` is a set comprehension: braces with no `key: value`. It raises `TypeError: unhashable type: 'list'`, since a set cannot hold lists. A dict comprehension names both parts: `{key: value for key, _, value in (line.partition(": ") for line in lines)}`. `partition` always returns a 3-tuple, so the unpacking never fails, even on a line without the separator.

## Why it came up

Fixing a SonarQube warning on the frontmatter reader.

## Misconception

Wrote braces around split pairs expecting a dict; without `key: value` they build a set, which cannot hold lists.
