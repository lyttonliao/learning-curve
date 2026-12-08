---
number: 57
title: "Add a `commit` source kind instead of citing commits as `inferred`"
date: 2026-12-02
status: "accepted"
source: {kind: "transcript", ref: "9b32ddf7-040f-498f-b40c-713ee06a51dd:L320-342"}
---

# 0057. Add a `commit` source kind instead of citing commits as `inferred`

## Context

The decision skill should cite a named commit, but SHAs fit only `kind: "inferred"`, which means a backfilled guess.

## Options considered

- **Drop commit citations**: The decision skill cites only the session.
- **Cite as `inferred`**: Reuse the existing kind for any SHA.
- **Add `commit`** (chosen): A new kind sharing the SHA pattern with `inferred`.

## Decision

Add `commit`

## Tradeoffs

A schema change and a regenerated schema; the kind records provenance, so a decision the user stated is not labelled a guess.
