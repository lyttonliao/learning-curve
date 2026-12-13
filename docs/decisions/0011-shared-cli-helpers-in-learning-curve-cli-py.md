---
number: 11
title: "Shared CLI helpers in `learning_curve/cli.py`"
date: 2026-11-22
status: "accepted"
source: {kind: "transcript", ref: "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L607-617"}
---

# 0011. Shared CLI helpers in `learning_curve/cli.py`

## Context

The ADR CLI needed the same `_fail` and read, parse and validate block as `validate`.

## Options considered

- **New cli.py module** (chosen): `fail` and `load_decision` public in one module both CLIs import.
- **Import _fail from validate**: Reuse the private helper across modules.
- **Duplicate**: Copy the block into `adr.py`.

## Decision

New cli.py module

## Tradeoffs

A refactor commit before the ADR CLI, in exchange for one copy of the error handling.
