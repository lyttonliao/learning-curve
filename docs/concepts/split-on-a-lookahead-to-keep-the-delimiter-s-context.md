---
title: "Split on a lookahead to keep the delimiter's context"
kind: "concept"
category: "Regular expressions"
part: "fundamentals"
importance: 1
rubric: {"usage": {"reason": "No entry point splits the digest; only ad-hoc analysis does.", "grade": 0}, "gap_cost": {"reason": "A split on `\\n\\nL` cuts entries in half and the size numbers come out wrong, noticed when an entry looks truncated.", "grade": 1}, "centrality": {"reason": "A regex technique inside parsing.", "grade": 1}, "level": {"reason": "Split on a lookahead to keep delimiter context; mid-level regex.", "grade": 1}}
session_ids: ["a58a1084-601e-4cd9-8979-d86f425c460e"]
sources: [{"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L136-141"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L38-44"}]
tags: ["regex"]
---

# Split on a lookahead to keep the delimiter's context

## Explanation

Splitting the digest on `"\n\nL"` breaks a message whose paragraph starts with L ("Looks good") and strips the `L` from every entry but the first. `re.split(r'\n\n(?=L\d+ (?:user|assistant): )', d)` splits only where a real entry header follows; the lookahead `(?=...)` matches a position without consuming text, so each entry keeps its header.

## Why it came up

The dev asked what the measurement command did.
