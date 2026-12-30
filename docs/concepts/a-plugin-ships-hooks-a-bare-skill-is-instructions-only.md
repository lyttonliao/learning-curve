---
title: "A plugin ships hooks; a bare skill is instructions only"
kind: "concept"
category: "Hooks and plugins"
part: "tools"
importance: 15
rubric: {"usage": {"reason": "The hook and every skill-run CLI go through the plugin's `${CLAUDE_PLUGIN_ROOT}`; only pytest does not: 16 of 17.", "grade": 3}, "gap_cost": {"reason": "The dev ships capture as a bare skill; no hook can run at session end, so capture needs a plugin and a redesign of the install.", "grade": 3}, "centrality": {"reason": "Opens the manifest and layout section the plugin chapter starts with.", "grade": 2}, "level": {"reason": "Plugin packaging for an agent tool is learned on the job.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:docs/decisions/0022-ship-as-a-claude-code-plugin-not-a-bare-skill.md:L17-18"}, {"kind": "code", "ref": "6c3f50b:README.md:L18-26"}, {"kind": "commit", "ref": "7ebbe51"}]
tags: ["plugins"]
---

# A plugin ships hooks; a bare skill is instructions only

## Explanation

A Claude Code skill is instructions Claude follows when it runs. A plugin is a folder that bundles skills, hooks and scripts, loaded by Claude Code, with `${CLAUDE_PLUGIN_ROOT}` resolving its install path. Capture at session end must be a hook, so it needs a plugin.

## Why it came up

Automatic capture at session end has to be a hook, and the README needed an install that lasts beyond one run.
