---
number: 7
title: "`--schema` is a flag on `validate`, not a subcommand"
date: 2026-11-20
status: "provisional"
source: {kind: "transcript", ref: "601fbf50-9f56-497a-9cce-540b484246a6:L440-450"}
upgrade_trigger: "`validate` grows another job, or a flag combination causes a real mistake."
---

# 0007. `--schema` is a flag on `validate`, not a subcommand

## Context

`validate` both validates a payload and prints the model's JSON Schema.

## Options considered

- **Flag on validate** (chosen): Three-line branch in the same entry point; the guide's spec asks for it.
- **Subcommands**: `validate check` and `validate schema`, each with its own arguments, so invalid combinations cannot be typed.
- **Separate function**: Schema printing in its own function, `main` a thin dispatcher.

## Decision

Flag on validate

## Tradeoffs

Smallest thing that works, but `main` does two jobs and `--schema payload.json` silently ignores the file.

## Upgrade trigger

`validate` grows another job, or a flag combination causes a real mistake.
