---
title: "Digest entries keep the transcript's own line numbers"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 12
rubric: {"usage": {"reason": "`transcript` emits the markers and `validate`, `adr` and `notes` check citations against them: 4 of 9.", "grade": 2}, "gap_cost": {"reason": "Digest renumbers its lines; every citation points at the wrong transcript line, a silent error found only when someone follows one, and all notes must be re-cited.", "grade": 3}, "centrality": {"reason": "Opens the provenance section: citations must point at the source.", "grade": 2}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722", "a58a1084-601e-4cd9-8979-d86f425c460e"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L641"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L656"}, {"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L103-118"}]
tags: ["transcript", "citations"]
---

# Digest entries keep the transcript's own line numbers

## Explanation

`digest` counts every raw line with `enumerate(f, start=1)` before skipping any, so an entry prints `L5` when it is line 5 of the JSONL, even after about 800 of 901 lines are dropped. A citation must point at something a reader can open and check (`sed -n 5p session.jsonl`); the digest is a throwaway view.

## Why it came up

Quiz before chunk 2 of the digest.
