---
number: 4
title: "CLI entry points return an exit code; only `__main__` exits"
date: 2026-11-20
status: "accepted"
source: {kind: "transcript", ref: "601fbf50-9f56-497a-9cce-540b484246a6:L107-120"}
---

# 0004. CLI entry points return an exit code; only `__main__` exits

## Context

The `validate` CLI needs exit codes, and its tests need to check them.

## Options considered

- **main(argv) returns int** (chosen): `__main__` passes the return value to `sys.exit`; a test asserts `main([...]) == 1`.
- **main calls sys.exit**: Each failure exits in place; tests must catch `SystemExit` and read its code.

## Decision

main(argv) returns int

## Tradeoffs

Tests stay plain asserts and need no process; `argparse` usage errors still raise `SystemExit(2)`, the one exit `main` cannot avoid.
