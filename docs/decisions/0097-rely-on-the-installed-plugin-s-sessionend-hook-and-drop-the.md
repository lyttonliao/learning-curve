---
number: 97
title: "Rely on the installed plugin's SessionEnd hook and drop the local copy"
date: 2026-12-17
status: "accepted"
source: {kind: "commit", ref: "b59e0d6"}
---

# 0097. Rely on the installed plugin's SessionEnd hook and drop the local copy

## Context

ADR 0074 added a SessionEnd hook in .claude/settings.local.json because the plugin was not installed. The plugin is now installed and its hook fires too, so every session ran two hooks in the same second. Both checked the queue before either appended, so 3 of 18 queued sessions were queued twice.

## Options considered

- **Remove the local hook** (chosen): One hook, the plugin's own; the SessionEnd budget falls from the local hook's 10 s to the default 1.5 s, since a plugin hook's timeout cannot raise it.
- **Keep the local hook, disable the plugin hook here**: Keeps the 10 s budget, but this repo's sessions never exercise the plugin's real hook.

## Decision

Remove the local hook

## Tradeoffs

Capture now depends on the plugin staying installed and enabled. The hook gets 1.5 s; it takes about 0.1 s warm, and a slow uv sync could still exceed it. A cancelled run shows in ~/.learning-curve/hook.log as a started line with no finished line.
