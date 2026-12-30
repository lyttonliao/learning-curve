---
title: "`--plugin-dir` loads a plugin for one run; a marketplace installs it"
kind: "concept"
category: "Hooks and plugins"
part: "tools"
importance: 6
rubric: {"usage": {"reason": "Only `course session-end`, run by the plugin's hook, depends on the plugin being loaded: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev loads the plugin with `--plugin-dir`; resumed sessions end with no hook and are never queued, unnoticed until the queue looks short, recoverable only while transcripts last 30 days.", "grade": 2}, "centrality": {"reason": "Opens the section on shipping a plugin: how it gets loaded at all.", "grade": 2}, "level": {"reason": "Plugin loading versus installing is a tool behavior learned in use.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:.claude-plugin/marketplace.json:L1-11"}, {"kind": "code", "ref": "6c3f50b:.claude-plugin/plugin.json:L1-5"}, {"kind": "commit", "ref": "7ebbe51"}, {"kind": "commit", "ref": "fab8eab"}]
tags: ["claude-code", "plugins", "distribution"]
---

# `--plugin-dir` loads a plugin for one run; a marketplace installs it

## Explanation

`claude --plugin-dir <path>` loads a plugin only for that launch, so a session resumed without the flag runs without the plugin's hooks. Installing makes it stick: `.claude-plugin/marketplace.json` lists plugins by `name` and `source` (`./`, the repo itself), and `.claude-plugin/plugin.json` names the plugin and its version. A repo holding both files is its own marketplace: add it once, install the plugin, and every later session loads it.

## Why it came up

The SessionEnd hook that queues each session only runs where the plugin is loaded; sessions resumed without `--plugin-dir` were never captured, so the repo became an installable marketplace.
