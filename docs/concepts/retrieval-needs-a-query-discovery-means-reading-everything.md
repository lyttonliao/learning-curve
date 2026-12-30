---
title: "Retrieval needs a query; discovery means reading everything"
kind: "tradeoff"
category: "Pipeline design"
part: "fundamentals"
importance: 12
rubric: {"usage": {"reason": "The skills read the whole `transcript` digest, and `code files` and `code history` for a harvest, instead of retrieving: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev builds retrieval for extraction; concepts nobody queried for are never extracted, and the course silently lacks them, needing a redesign of extraction.", "grade": 3}, "centrality": {"reason": "Opens the section on choosing an LLM pipeline shape.", "grade": 2}, "level": {"reason": "Retrieval needs a query; open-ended discovery needs full reading (map-reduce); LLM-system design.", "grade": 2}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L438-446"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0031-read-the-whole-digest-for-extraction-no-rag-or-embeddings.md:L17-18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0031-read-the-whole-digest-for-extraction-no-rag-or-embeddings.md:L26"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L177"}]
tags: ["llm", "rag"]
---

# Retrieval needs a query; discovery means reading everything

## Explanation

Retrieval-augmented generation (RAG) ranks chunks by similarity to a query. "What matters in this session?" is not a useful query, and a concept the dev got wrong has no embedding signature, so finding the important concepts means reading every chunk: map-reduce extraction. RAG fits once there is a real query, such as "quiz me on regex" across many sessions' notes. One session's digest, about 15k tokens, can be read whole.

## Why it came up

The dev proposed chunking plus RAG to find important concepts.

## Misconception

Proposed RAG to find the important concepts; retrieval answers a query and cannot rank what nobody asked about.
