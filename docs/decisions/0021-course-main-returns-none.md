---
number: 21
title: "`course.main` returns None"
date: 2026-11-24
status: "superseded-by-0098"
source: {kind: "transcript", ref: "c683d3df-d28b-44ba-8e33-93fbc8982722:L229-246"}
---

# 0021. `course.main` returns None

## Context

SonarQube S3516: `main` always returned 0, since failures raise or are swallowed on purpose.

## Options considered

- **Return None** (chosen): No return value; the `__main__` block calls `main` without `sys.exit`.
- **Return int**: Keep the exit-code convention of the other CLIs.

## Decision

Return None

## Tradeoffs

A return value would imply an error path that does not exist; the module differs from `validate` and `adr`.
