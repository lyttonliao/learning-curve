---
number: 25
title: "Drop harness wrappers by exact prefix"
date: 2026-11-25
status: "accepted"
source: {kind: "transcript", ref: "a58a1084-601e-4cd9-8979-d86f425c460e:L126-141"}
---

# 0025. Drop harness wrappers by exact prefix

## Context

Claude Code stores `/clear` wrappers as user text with `isMeta` false.

## Options considered

- **Exact prefixes** (chosen): Drop entries starting with `<command-name>`, `<local-command` or `<system-reminder>`.
- **Any leading `<`**: Drop every entry that starts with a tag.

## Decision

Exact prefixes

## Tradeoffs

A new wrapper type leaks through until added, but real messages that start with a tag (a pasted `<Button>`) are kept.
