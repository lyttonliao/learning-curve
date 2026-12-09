---
title: "`dict.setdefault` keeps the first writer"
kind: "concept"
category: "Python language"
part: "fundamentals"
importance: 1
rubric: {"usage": {"reason": "Only `notes` pre-flight records targets: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev uses plain assignment; duplicate errors chain and the user follows links to find the group, a readability fix.", "grade": 1}, "centrality": {"reason": "A footnote: AI picks either and both catch every duplicate.", "grade": 0}, "level": {"reason": "dict.setdefault semantics is beginner Python", "grade": 0}}
session_ids: ["f7710491-3143-44c8-b144-6ad569bbbbbd"]
sources: [{"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L360"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L379"}]
tags: ["python", "dict"]
---

# `dict.setdefault` keeps the first writer

## Explanation

`d.setdefault(k, v)` stores `v` only if `k` is absent, so the first index that targets a note path stays its owner. For a payload `[A, A, A]`, both `duplicate_target` errors say "same note as concept 0". With `d[k] = v`, each write replaces the owner, so the messages chain: 1 points to 0, 2 points to 1.

## Why it came up

Quiz on the pre-flight `targets` dict.
