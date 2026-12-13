---
number: 3
title: "One model validator per cross-field rule"
date: 2026-11-18
status: "accepted"
source: {kind: "transcript", ref: "986bed3c-0c09-43de-bb13-a65782b0cb7e:L340-344"}
---

# 0003. One model validator per cross-field rule

## Context

`Decision` has two cross-field rules: `chosen` is an option name, and `upgrade_trigger` depends on `status`.

## Options considered

- **One validator per rule** (chosen): Each rule is a named method, easy to find and test, one parametrize case each.
- **One collecting validator**: Gathers every violation into a list and raises once, so all errors show in one pass.

## Decision

One validator per rule

## Tradeoffs

A payload breaking both rules reports only the first error, since after-validators stop at the first raise; fix-then-resubmit is fine for Claude's retry loop.
