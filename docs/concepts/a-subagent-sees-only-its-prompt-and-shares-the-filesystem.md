---
title: "A subagent sees only its prompt and shares the filesystem"
kind: "concept"
category: "Hooks and plugins"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "Context only: subagents run outside the 17 entry points.", "grade": 0}, "gap_cost": {"reason": "Two blind graders write to one scratch path; one score silently uses the other's output, and the agreement number is wrong until rerun.", "grade": 2}, "centrality": {"reason": "Opens the section on running blind graders.", "grade": 2}, "level": {"reason": "Subagents start with only their prompt yet share disk; a tool behavior learned in use.", "grade": 1}}
session_ids: ["0533bd23-2473-4388-a5bd-83fa056cc10c", "6a9fdc9c-0206-4024-852f-2d06e022e086"]
sources: [{"kind": "transcript", "ref": "0533bd23-2473-4388-a5bd-83fa056cc10c:L99"}, {"kind": "transcript", "ref": "0533bd23-2473-4388-a5bd-83fa056cc10c:L223"}, {"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L939-972"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L222"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0066-run-the-drift-check-as-two-blind-subagent-extractions.md:L18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0066-run-the-drift-check-as-two-blind-subagent-extractions.md:L26"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0103-holistic-harvest-fans-out-one-subagent-per-area-history-page.md:L19"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0103-holistic-harvest-fans-out-one-subagent-per-area-history-page.md:L27"}, {"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L32"}, {"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L37"}]
tags: ["subagents", "claude-code"]
---

# A subagent sees only its prompt and shares the filesystem

## Explanation

A subagent starts cold: it gets only the prompt the main session writes, not the chat, and only its final report comes back. So a rule like "don't read `evals/`" must be in the prompt. It does share the disk: two parallel extraction agents wrote a generator script to the same scratchpad path, so one could overwrite the other's input. Give each agent its own output path and check the outputs differ. Each costs about 75K tokens here. Agents editing code in parallel can each get a git worktree.

## Why it came up

Two parallel extraction agents used the same scratchpad script path; later, the dev asked how subagent tasks are managed.
