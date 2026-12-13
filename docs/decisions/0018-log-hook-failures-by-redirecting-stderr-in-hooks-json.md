---
number: 18
title: "Log hook failures by redirecting stderr in hooks.json"
date: 2026-11-24
status: "accepted"
source: {kind: "transcript", ref: "c683d3df-d28b-44ba-8e33-93fbc8982722:L530-544"}
---

# 0018. Log hook failures by redirecting stderr in hooks.json

## Context

Fail-open hides hook failures; the user wants no failure missed.

## Options considered

- **Shell redirect in hooks.json** (chosen): Append stderr to `~/.learning-curve/hook.log`; catches failures before `main` runs.
- **.course/hook.log from Python**: Per project, but misses pre-`main` and not-opted-in failures.
- **Python logging with rotation**: Timestamps and rotation, same coverage gap as writing from Python.
- **claude --debug**: No code, but keeps nothing.

## Decision

Shell redirect in hooks.json

## Tradeoffs

Catches the most failures with the least code, but ties logging to the command string in `hooks.json`.
