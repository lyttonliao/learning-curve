---
number: 55
title: "`notes --check` dry-runs the write path instead of a separate validator"
date: 2026-12-01
status: "accepted"
source: {kind: "transcript", ref: "9b32ddf7-040f-498f-b40c-713ee06a51dd:L162-258"}
---

# 0055. `notes --check` dry-runs the write path instead of a separate validator

## Context

The skill must validate concepts before review, but `notes` always wrote and `validate` checks only a `Decision`.

## Options considered

- **`--check` flag on `notes`** (chosen): Run every check including pre-flight, print the paths, return before the write loop.
- **Separate validator**: A check-only command for concepts beside `validate`.

## Decision

`--check` flag on `notes`

## Tradeoffs

About three lines plus a test; the check cannot drift from what the write checks, but a separate command could pass a payload the write then rejects.
