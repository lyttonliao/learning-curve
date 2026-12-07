---
number: 22
title: "Ship as a Claude Code plugin, not a bare skill"
date: 2026-11-24
status: "accepted"
source: {kind: "transcript", ref: "c683d3df-d28b-44ba-8e33-93fbc8982722:L377"}
---

# 0022. Ship as a Claude Code plugin, not a bare skill

## Context

Automatic capture at session end has to be a hook.

## Options considered

- **Plugin** (chosen): A folder bundling skills, hooks and scripts, loaded by Claude Code; `${CLAUDE_PLUGIN_ROOT}` resolves the install path.
- **Bare skill**: Instructions only; cannot ship hooks.

## Decision

Plugin

## Tradeoffs

A manifest and hook registration to maintain, in exchange for capture that runs without the user.
