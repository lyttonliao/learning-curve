---
number: 108
title: "A tool-less plugin subagent grades quiz answers"
date: 2026-12-30
status: "accepted"
source: {kind: "commit", ref: "f420f1a"}
---

# 0108. A tool-less plugin subagent grades quiz answers

## Context

The grader must judge an answer only against the material its question came from. The main thread has seen the reader's history and the whole course, and a grader with tools could read the answer log, other notes or the web.

## Options considered

- **Plugin subagent with no tools** (chosen): `agents/grader.md` with `tools: []` and `omitClaudeMd: true`; the skill passes section, notes, cited code, question and answer in the prompt, and gets back reason and verdict.
- **Headless claude -p**: Fires the installed plugin's SessionEnd hook and adds a subprocess per answer.
- **Main thread grades**: No extra call, but the grader sees everything the session holds.

## Decision

Plugin subagent with no tools

## Tradeoffs

It is only as blind as its prompt is narrow. It shares a model family with the question writer: in eval run 1 it agreed with the planted key at kappa 0.85 but with the dev's blind labels at 0.49. It runs only where the plugin is loaded; the eval had to use a headless stand-in.
