---
number: 5
title: "Validation errors print as JSON on stdout"
date: 2026-11-20
status: "accepted"
source: {kind: "transcript", ref: "601fbf50-9f56-497a-9cce-540b484246a6:L135"}
---

# 0005. Validation errors print as JSON on stdout

## Context

`validate` must report errors as JSON to Claude, its main consumer.

## Options considered

- **stdout** (chosen): One stream for results and errors; the JSON body's `type` tells failures apart.
- **stderr**: Convention: errors on stderr, results on stdout.

## Decision

stdout

## Tradeoffs

Breaks the stderr convention so the consumer reads one stream; one exit code (1) covers every failure since the body carries the type.
