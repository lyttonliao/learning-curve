---
title: "Skill placeholders are substituted before Claude reads the body"
kind: "concept"
category: "Hooks and plugins"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "No entry point's code runs through it; it shapes the payload the skill passes to `validate`.", "grade": 0}, "gap_cost": {"reason": "Substitution fails silently; an ADR cites `CLAUDE_SESSION_ID:L1`, which passes the regex and points at nothing, fixed by hand.", "grade": 2}, "centrality": {"reason": "A detail inside the section on skills.", "grade": 1}, "level": {"reason": "Tool gotcha: skill placeholders are substituted before Claude reads the body.", "grade": 1}}
session_ids: ["9b32ddf7-040f-498f-b40c-713ee06a51dd", "b527d9b4-0b65-4f5f-8102-34898b24483c"]
sources: [{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L320-339"}, {"kind": "transcript", "ref": "b527d9b4-0b65-4f5f-8102-34898b24483c:L118"}]
tags: ["claude-code", "skills"]
---

# Skill placeholders are substituted before Claude reads the body

## Explanation

`$ARGUMENTS` and `${CLAUDE_SESSION_ID}` in a skill body are replaced with the typed arguments and the session id before Claude sees the text: `/learning-curve:decision use DuckDB` passes `use DuckDB`, and `${CLAUDE_PLUGIN_ROOT}` became the repo path in a live run. If a substitution fails, the literal text stays, so the skill checks for `${CLAUDE_SESSION_ID}` itself rather than trusting the ref regex.

## Why it came up

Writing the `decision` skill, which cites the current session. Confirmed in the first live `/learning-curve` run.
