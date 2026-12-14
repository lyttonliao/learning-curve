---
number: 90
title: "Pin a code ref to a commit"
date: 2026-12-13
status: "accepted"
source: {kind: "commit", ref: "00a29f5"}
---

# 0090. Pin a code ref to a commit

## Context

Code-only courses (open question 21) need a code source kind so a note can cite the code that teaches its concept. The cited file keeps changing after the note is written, so the ref format decides whether a citation still points at the lines it meant.

## Options considered

- **Pinned to a commit** (chosen): Ref is <sha>:<path>:L<n>[-<m>], like a GitHub permalink; the cited lines never move.
- **Working-tree path**: Ref is <path>:L<n>; short and shows current code, but any edit above the range silently shifts what it cites.

## Decision

Pinned to a commit

## Tradeoffs

The ref is longer and shows old code once the file changes, so a drift review (Phase 1 step 6) must find notes whose cited file changed since the sha and re-cite or rewrite them.
