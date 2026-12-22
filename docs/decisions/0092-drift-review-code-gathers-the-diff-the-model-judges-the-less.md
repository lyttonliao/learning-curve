---
number: 92
title: "Drift review: code gathers the diff, the model judges the lesson"
date: 2026-12-13
status: "accepted"
source: {kind: "commit", ref: "ed9c3fe"}
---

# 0092. Drift review: code gathers the diff, the model judges the lesson

## Context

Code refs are pinned to a commit, so a note can go stale when its cited file changes. A diff alone does not say whether the concept the note teaches changed: a rename keeps the lesson, a changed tradeoff alters it, a deleted feature ends it.

## Options considered

- **Code gathers, model judges** (chosen): Code lists notes whose cited file changed since the ref's sha (git diff --quiet <sha> HEAD -- <path> fails) with that diff; the model rules each lesson unchanged, changed or gone.
- **Code only**: Any change to a cited file flags the note stale, or re-cites it at HEAD, with no judgment of the lesson.

## Decision

Code gathers, model judges

## Tradeoffs

One model call per changed note, and a verdict can be wrong, so it needs its own check: a rename, a changed tradeoff and a deleted feature on this repo must each get the right verdict.
