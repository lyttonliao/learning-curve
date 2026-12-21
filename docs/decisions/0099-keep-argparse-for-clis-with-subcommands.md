---
number: 99
title: "Keep argparse for CLIs with subcommands"
date: 2026-12-20
status: "accepted"
source: {kind: "commit", ref: "47ac49f"}
---

# 0099. Keep argparse for CLIs with subcommands

## Context

ADR 0006 chose argparse provisionally, to revisit once a CLI needed subcommands. That trigger fired: `course` and `code` use `add_subparsers`. `transcript` indexed argv[0] by hand and crashed with IndexError when run with no file.

## Options considered

- **argparse** (chosen): Stdlib; subparsers cover course and code; gives every CLI the same usage error and exit 2.
- **typer**: Type-hint driven, terser for subcommands, but adds a dependency.

## Decision

argparse

## Tradeoffs

More verbose than typer, in exchange for zero dependencies; `transcript` now parses with argparse too.
