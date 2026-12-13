---
title: "The digest keeps conversation, not bookkeeping"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 8
rubric: {"usage": {"reason": "`transcript` builds the digest, which the skill reads: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev keeps `tool_use` blocks; the digest bloats past one context and extraction must be redone with a tighter filter.", "grade": 2}, "centrality": {"reason": "Core of pipeline design: give the model only the signal it needs.", "grade": 3}, "level": {"reason": "Strip noise before LLM input, keeping only conversation; practical preprocessing.", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L151-166"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L656"}]
tags: ["transcript", "llm"]
---

# The digest keeps conversation, not bookkeeping

## Explanation

A Claude Code transcript is JSONL, one typed entry per line. In a 901-line session, 157 were `assistant` and 109 `user`; the rest (`attachment`, `api-request`, `file-history-snapshot`, `system`) is bookkeeping. Assistant entries hold `thinking`, `tool_use` and `text` blocks. Decisions happen in conversation, so the digest keeps `user` entries minus harness noise and only assistant `text`, shrinking 1.6 MB to about 11 KB.

## Why it came up

The Step 4 pre-check on which entry types the digest keeps.
