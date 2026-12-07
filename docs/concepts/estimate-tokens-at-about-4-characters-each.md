---
title: "Estimate tokens at about 4 characters each"
kind: "concept"
category: "Pipeline design"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Sizes the `transcript` output the skill reads: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev ignores digest size; a large session overflows one extraction context and must be split and rerun.", "grade": 2}, "centrality": {"reason": "Rule-of-thumb sizing detail; useful but a footnote-level estimate", "grade": 1}}
session_ids: ["a58a1084-601e-4cd9-8979-d86f425c460e"]
sources: [{"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L154-159"}, {"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L191"}]
tags: ["llm", "tokens"]
---

# Estimate tokens at about 4 characters each

## Explanation

An 82k-character digest is about 20k tokens at roughly 4 characters per token; after the cap, 61k characters is about 15k. The session itself made 79 API requests and cost $2.86, so one extraction request per session is small; the risk is a session several times larger. Measure several sessions before fixing a whole-digest threshold.

## Why it came up

The dev asked whether the token cost per session is worth it.
