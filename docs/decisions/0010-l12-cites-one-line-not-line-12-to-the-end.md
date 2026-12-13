---
number: 10
title: "`L12` cites one line, not line 12 to the end"
date: 2026-11-22
status: "accepted"
source: {kind: "transcript", ref: "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L195-202"}
---

# 0010. `L12` cites one line, not line 12 to the end

## Context

A transcript ref without an end line could mean one line or everything after it.

## Options considered

- **Single line** (chosen): `L12` is line 12, like GitHub's `#L12`; a range is written `L12-N`.
- **To end of document**: `L12` means from line 12 onward.

## Decision

Single line

## Tradeoffs

Citing a long span needs the real last line, but every ref stays checkable and keeps its meaning when the transcript grows.
