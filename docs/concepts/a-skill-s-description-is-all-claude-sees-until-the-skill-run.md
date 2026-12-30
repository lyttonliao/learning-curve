---
title: "A skill's description is all Claude sees until the skill runs"
kind: "concept"
category: "Hooks and plugins"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "No entry point's code runs through it; it decides when the skill that calls them starts.", "grade": 0}, "gap_cost": {"reason": "Dev writes a vague `description` on a model-invoked skill; it fires mid-task or never, seen on first use, a one-line fix.", "grade": 1}, "centrality": {"reason": "Opens the section on skills: what Claude reads and when.", "grade": 2}, "level": {"reason": "Tool gotcha: only a skill's description is loaded until it runs, so it governs triggering.", "grade": 1}}
session_ids: ["9b32ddf7-040f-498f-b40c-713ee06a51dd"]
sources: [{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L86-91"}, {"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L320"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0054-learning-curve-runs-only-when-the-user-types-it.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0054-learning-curve-runs-only-when-the-user-types-it.md:L17"}, {"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L2-4"}, {"kind": "code", "ref": "6c3f50b:skills/decision/SKILL.md:L2-3"}, {"kind": "code", "ref": "6c3f50b:skills/select/SKILL.md:L2-4"}]
tags: ["claude-code", "skills"]
---

# A skill's description is all Claude sees until the skill runs

## Explanation

At startup Claude Code loads only each skill's `name` and `description`; the body loads when the skill runs (progressive disclosure). So `description` alone decides whether Claude starts the skill on its own, and its wording matters more than the body's for triggering. `disable-model-invocation: true` turns that off: only the user's `/learning-curve` starts it, and `description` just labels the `/` menu. Skill frontmatter describes the skill, not the notes it writes.

## Why it came up

Drafting the `learning-curve` skill's frontmatter, then choosing user- vs model-invoked for the `decision` skill.

## Misconception

Thought the skill's frontmatter should hold `title`, `concepts` and `tags`; those belong to each concept note's frontmatter, written by `render_concept`.
