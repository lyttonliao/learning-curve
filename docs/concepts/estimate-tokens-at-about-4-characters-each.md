---
title: "Estimate tokens at about 4 characters each"
kind: "concept"
category: "Pipeline design"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Sizes the `transcript` output the skill reads: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev ignores digest size; a large session overflows one extraction context and must be split and rerun.", "grade": 2}, "centrality": {"reason": "Rule-of-thumb sizing detail; useful but a footnote-level estimate", "grade": 1}, "level": {"reason": "Roughly 4 characters per token is common LLM working knowledge.", "grade": 1}}
session_ids: ["a58a1084-601e-4cd9-8979-d86f425c460e", "4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L154-159"}, {"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L191"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L397-412"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0023-cap-each-digest-entry-at-2-000-characters-keeping-the-head.md:L14"}]
tags: ["llm", "tokens"]
---

# Estimate tokens at about 4 characters each

## Explanation

An 82k-character digest is about 20k tokens at roughly 4 characters per token. Do not confuse that with a compression ratio: 1,951,074 raw characters down to a 58,878-character digest is 33 times smaller, and the digest is about 14,700 tokens. One extraction request per session is small; the risk is a session several times larger. Measure several sessions before fixing a whole-digest threshold.

## Why it came up

The dev asked whether the token cost per session is worth it, and later read the size reduction as tokens.

## Misconception

Read the 33x raw-to-digest ratio as about 40 characters per token; the rate is still about 4.
