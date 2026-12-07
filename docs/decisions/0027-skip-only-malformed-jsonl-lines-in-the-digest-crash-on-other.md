---
number: 27
title: "Skip only malformed JSONL lines in the digest; crash on other bad input"
date: 2026-11-26
status: "accepted"
source: {kind: "transcript", ref: "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L155"}
---

# 0027. Skip only malformed JSONL lines in the digest; crash on other bad input

## Context

A copied transcript can end in a half-written line, and `json.loads` raises on it, crashing the digest.

## Options considered

- **Skip with continue** (chosen): Catch `JSONDecodeError` and continue; one bad line costs one entry.
- **Stop with break**: End the loop at the first bad line, which is usually the last one.
- **Catch everything**: Also swallow `UnicodeDecodeError`, non-object lines and missing keys.

## Decision

Skip with continue

## Tradeoffs

A truncated tail is expected and harmless; a wrong schema or bad encoding means the format changed, so it still crashes loudly. A corrupt mid-file line is dropped silently.
