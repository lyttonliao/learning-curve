---
title: "A digest entry is one JSONL line with text"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 3
rubric: {"usage": {"reason": "`transcript` builds entries, and `validate`, `adr` and `notes` check citations against them: 4 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev assumes an entry is a turn and cites a range across a tool call; the CLI rejects the inner line at once and the ref is fixed.", "grade": 1}, "centrality": {"reason": "Defines the unit of a digest entry; a detail of the digest format", "grade": 1}, "level": {"reason": "Knowing the unit of a log format (one line per block, not a request/response pair) before processing it.", "grade": 1}}
session_ids: ["a58a1084-601e-4cd9-8979-d86f425c460e"]
sources: [{"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L167-172"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L38-44"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L56-64"}]
tags: ["transcript"]
---

# A digest entry is one JSONL line with text

## Explanation

An entry is one `user` or `assistant` line that still has text after filtering, not a request/response pair. Claude Code writes a new `assistant` line per emitted block, and tool results come back as separate `user` lines, so one prompt at `L12` can produce dozens of raw lines with only `L76` as a text answer. One entry can be long, with several code blocks; the cap applies per entry.

## Why it came up

The dev asked what an entry is before answering the clip quiz.
