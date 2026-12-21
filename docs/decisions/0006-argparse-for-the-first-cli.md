---
number: 6
title: "argparse for the first CLI"
date: 2026-11-20
status: "superseded-by-0099"
source: {kind: "transcript", ref: "601fbf50-9f56-497a-9cce-540b484246a6:L135"}
upgrade_trigger: "A CLI needs subcommands (`course.py`: init, queue, done, session-end)."
---

# 0006. argparse for the first CLI

## Context

`validate` takes one optional file and one flag.

## Options considered

- **argparse** (chosen): Stdlib, no dependency; verbose but fine for two arguments; supports subcommands via `add_subparsers`.
- **typer**: Built on click, driven by type hints; nicer for subcommands.
- **click**: Decorator-based, widely used.

## Decision

argparse

## Tradeoffs

Zero dependencies at this size, at the cost of verbosity; revisit for `course.py`, which needs subcommands.

## Upgrade trigger

A CLI needs subcommands (`course.py`: init, queue, done, session-end).
