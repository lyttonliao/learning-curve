---
title: "Deterministic work is code; only judgment goes to the model"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 12
rubric: {"usage": {"reason": "Every entry point is code the skill calls instead of doing the step itself: 8 of 9.", "grade": 3}, "gap_cost": {"reason": "Dev puts numbering or validation in skill instructions; Claude numbers ADRs inconsistently and spends tokens, fixed by moving the step into a script.", "grade": 2}, "centrality": {"reason": "The core of pipeline design: deciding what code does and what the model does.", "grade": 3}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L377"}]
tags: ["design", "llm"]
---

# Deterministic work is code; only judgment goes to the model

## Explanation

Hooks are shell commands Claude Code runs on an event; scripts are run by a hook or by Claude through Bash; neither costs tokens. Skills are instructions Claude follows, and do. So copying a file, numbering ADRs and validating payloads are code, and deciding whether a chat passage is a real decision is the skill's job.

## Why it came up

The dev asked for the fundamentals of what the module and plugin do.
