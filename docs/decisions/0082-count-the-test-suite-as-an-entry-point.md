---
number: 82
title: "Count the test suite as an entry point"
date: 2026-12-06
status: "accepted"
source: {kind: "transcript", ref: "962fc379-f047-46cc-9274-c97f33685019:L12-124"}
---

# 0082. Count the test suite as an entry point

## Context

Tests were not entry points, so every test-practice note scored `usage` 0 and the `usage` 0 filter would drop all testing lessons.

## Options considered

- **Count pytest as an entry point** (chosen): The test suite becomes the 9th entry point.
- **Exempt usage 0 from the filter**: Keep a `usage` 0 note when its other exposure grade is above 0.

## Decision

Count pytest as an entry point

## Tradeoffs

Test notes get `usage` 1 or more, and the 9-entry-point count must stay current.
