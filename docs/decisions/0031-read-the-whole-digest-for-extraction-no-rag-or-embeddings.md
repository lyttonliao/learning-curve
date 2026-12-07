---
number: 31
title: "Read the whole digest for extraction; no RAG or embeddings"
date: 2026-11-26
status: "accepted"
source: {kind: "transcript", ref: "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L438-446"}
---

# 0031. Read the whole digest for extraction; no RAG or embeddings

## Context

The dev asked whether chunking plus retrieval-augmented generation (RAG) could find the important concepts without feeding the full transcript.

## Options considered

- **RAG**: Embed chunks and retrieve those nearest a query.
- **Read every chunk** (chosen): Map-reduce: read the whole digest, emit notes, merge; filter notes by plain fields.

## Decision

Read every chunk

## Tradeoffs

Every digest is read once in full; importance has no embedding signature, so retrieval cannot find what nobody asked about. Search is added only when notes outgrow one request.
