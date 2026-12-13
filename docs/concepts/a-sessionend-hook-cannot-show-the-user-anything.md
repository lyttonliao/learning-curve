---
title: "A SessionEnd hook cannot show the user anything"
kind: "concept"
category: "Hooks and plugins"
part: "tools"
importance: 6
rubric: {"usage": {"reason": "`course session-end` runs on SessionEnd: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev puts the quiz-ready prompt in SessionEnd; it never shows, and readiness silently does nothing until it moves to SessionStart.", "grade": 2}, "centrality": {"reason": "Opens the section on hook timing.", "grade": 2}, "level": {"reason": "Tool gotcha: a SessionEnd hook runs after the user leaves and cannot show output.", "grade": 1}}
session_ids: ["562f8231-d95b-4653-aad7-25d755f162a8"]
sources: [{"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L201"}, {"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L272"}]
tags: ["hooks", "claude-code"]
---

# A SessionEnd hook cannot show the user anything

## Explanation

A hook reaches the user only if it runs while they are still there. SessionEnd runs as the user leaves, so it suits silent work like copying the transcript. A prompt such as "quiz ready" belongs in a SessionStart hook, whose output reaches the next session. Running extraction inside SessionEnd would also mean a hidden `claude -p` call every session and skip the user's review step.

## Why it came up

The dev proposed deciding quiz readiness when the SessionEnd hook fires.
