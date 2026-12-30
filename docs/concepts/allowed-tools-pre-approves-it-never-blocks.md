---
title: "`allowed-tools` pre-approves; it never blocks"
kind: "concept"
category: "Hooks and plugins"
part: "tools"
importance: 1
rubric: {"usage": {"reason": "No entry point's code runs through it; it governs prompts around the skill's calls.", "grade": 0}, "gap_cost": {"reason": "Dev relies on `allowed-tools` to keep the skill off raw transcripts; it reads them anyway at token cost, noticed in review, fixed with a deny rule.", "grade": 1}, "centrality": {"reason": "A detail inside the section on skills.", "grade": 1}, "level": {"reason": "Tool gotcha: allowed-tools pre-approves a prefix and never blocks other commands.", "grade": 1}}
session_ids: ["9b32ddf7-040f-498f-b40c-713ee06a51dd"]
sources: [{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L91"}, {"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L116-121"}, {"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L5"}, {"kind": "code", "ref": "6c3f50b:skills/drift/SKILL.md:L5"}, {"kind": "code", "ref": "6c3f50b:skills/decision/SKILL.md:L5"}]
tags: ["claude-code", "permissions", "least-privilege"]
---

# `allowed-tools` pre-approves; it never blocks

## Explanation

`allowed-tools: Bash(uv run *)` pre-approves only commands starting with `uv run `; `*` matches what follows that prefix, not any command. `cat x.jsonl` does not match, so it falls back to normal permissions: a prompt, or silent if the user's settings allow `cat`. The field only adds permissions. Blocking needs a `permissions.deny` rule, and even that misses file reads inside a subprocess such as the transcript CLI.

## Why it came up

Quiz: does the skill's `allowed-tools` stop a raw transcript `cat`?

## Misconception

Thought the wildcard lets everything run and that the session-id regex keeps raw transcripts from being read; the regex guards only paths built by the CLI.
