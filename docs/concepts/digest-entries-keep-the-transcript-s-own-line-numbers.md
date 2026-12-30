---
title: "Digest entries keep the transcript's own line numbers"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 12
rubric: {"usage": {"reason": "`transcript` emits the markers and `validate`, `adr` and `notes` check citations against them: 4 of 17.", "grade": 2}, "gap_cost": {"reason": "Digest renumbers its lines; every citation points at the wrong transcript line, a silent error found only when someone follows one, and all notes must be re-cited.", "grade": 3}, "centrality": {"reason": "Opens the provenance section: citations must point at the source.", "grade": 2}, "level": {"reason": "Keep original line numbers through filtering so citations stay valid; careful processing detail.", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722", "a58a1084-601e-4cd9-8979-d86f425c460e", "4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L641"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L656"}, {"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L103-118"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L175-190"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L380-386"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L35"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L43"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L38-47"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L23-33"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L83-106"}]
tags: ["transcript", "citations"]
---

# Digest entries keep the transcript's own line numbers

## Explanation

`digest` counts every raw line with `enumerate(f, start=1)` before skipping any, so an entry prints `L5` when it is line 5 of the JSONL, even after about 800 of 901 lines are dropped. Blank, malformed and filtered lines still count: with line 2 malformed, the digest shows `L1` then `L3`, and the gap is the only trace. A citation must point at something a reader can open and check (`sed -n 5p session.jsonl`); the digest is a throwaway view.

## Why it came up

Quiz before chunk 2 of the digest, and quizzes on skipped lines.
