---
number: 62
title: "One category per note; cross-cutting labels go in tags"
date: 2026-12-03
status: "accepted"
source: {kind: "transcript", ref: "4c397b59-1599-4c59-a9a0-25bdc88630ac:L222-243"}
---

# 0062. One category per note; cross-cutting labels go in tags

## Context

The dev asked whether a note built from several sessions should carry several categories.

## Options considered

- **Several categories per note**: A note can sit under every topic it touches.
- **One category plus tags** (chosen): Category is a partition, every note in exactly one; `tags` hold free-form cross-links.

## Decision

One category plus tags

## Tradeoffs

Note counts, dropping a category and course sections each need a partition; several categories would double-count notes, make drops ambiguous, and duplicate prose and quiz questions across sections. A note that seems to hold two concepts should be two notes.
