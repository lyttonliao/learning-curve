---
number: 54
title: "`/learning-curve` runs only when the user types it"
date: 2026-12-02
status: "accepted"
source: {kind: "transcript", ref: "9b32ddf7-040f-498f-b40c-713ee06a51dd:L91-320"}
---

# 0054. `/learning-curve` runs only when the user types it

## Context

A skill's `description` is loaded at startup so Claude can start the skill on its own. `disable-model-invocation: true` keeps the description out of context, so only the user can start the skill.

## Options considered

- **User-invoked** (chosen): `disable-model-invocation: true`: only the user starts it by typing the command.
- **Model-invoked**: Claude starts the skill when the conversation matches its `description`.

## Decision

User-invoked

## Tradeoffs

A review is a sit-down activity, so Claude never offers one unprompted nor starts one mid-task. The `decision` skill takes the other option: logging a decision is one-off, so "log this decision" triggers it, and writing still waits for the user's yes.
