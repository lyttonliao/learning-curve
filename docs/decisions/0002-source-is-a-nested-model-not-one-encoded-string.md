---
number: 2
title: "Source is a nested model, not one encoded string"
date: 2026-11-18
status: "accepted"
source: {kind: "transcript", ref: "986bed3c-0c09-43de-bb13-a65782b0cb7e:L163-167"}
---

# 0002. Source is a nested model, not one encoded string

## Context

A decision's `source` needs a `kind` and a `ref` whose format depends on the kind.

## Options considered

- **Nested {kind, ref}** (chosen): Pydantic validates `kind` as a Literal; one validator checks `ref` against `kind`; errors name the field.
- **One string like transcript:abc:L12**: Hand-parsed; URLs contain colons, so splitting on `:` breaks; errors only say the source is invalid.

## Decision

Nested {kind, ref}

## Tradeoffs

More structure in the payload, in exchange for free validation of `kind`, precise error locations, `match source.kind` downstream and a clearer schema for Claude.
