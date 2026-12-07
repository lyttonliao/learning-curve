---
number: 45
title: "Write frontmatter lists as JSON instead of adding a YAML parser"
date: 2026-11-29
status: "accepted"
source: {kind: "transcript", ref: "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L138-177"}
---

# 0045. Write frontmatter lists as JSON instead of adding a YAML parser

## Context

The update path must read a note's `session_ids` and `sources` back, but `sources` was rendered as unquoted YAML flow maps.

## Options considered

- **YAML dependency**: Parse the frontmatter with a YAML library.
- **JSON-quoted values** (chosen): Render every value with `json.dumps`, so each line is `json.loads`-able.

## Decision

JSON-quoted values

## Tradeoffs

No new dependency and a three-line parser, but notes must keep one key per line, and notes in the old format cannot be read.
