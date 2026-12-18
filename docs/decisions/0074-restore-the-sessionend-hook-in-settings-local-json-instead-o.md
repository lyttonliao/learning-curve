---
number: 74
title: "Restore the SessionEnd hook in settings.local.json instead of installing the plugin"
date: 2026-12-04
status: "superseded-by-0097"
source: {kind: "transcript", ref: "562f8231-d95b-4653-aad7-25d755f162a8:L226-250"}
upgrade_trigger: "The plugin is feature-complete enough to install."
---

# 0074. Restore the SessionEnd hook in settings.local.json instead of installing the plugin

## Context

No session had been captured since 12-03: the local hook was removed and the plugin was not installed.

## Options considered

- **Install the plugin locally**: The intended setup, and it also tests the manifest.
- **Local hook in settings.local.json** (chosen): The plugin's command with `$CLAUDE_PROJECT_DIR`, in a gitignored file.

## Decision

Local hook in settings.local.json

## Tradeoffs

The setup is not committed, and the plugin manifest goes untested.

## Upgrade trigger

The plugin is feature-complete enough to install.
