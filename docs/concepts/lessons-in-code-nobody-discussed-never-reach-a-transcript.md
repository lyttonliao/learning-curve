---
title: "Lessons in code nobody discussed never reach a transcript"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 12
rubric: {"usage": {"reason": "`code tree`, `code files` and `code history` read the code for the harvest that fills this gap: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "The course silently misses every undiscussed AI-written concept; the dev builds on the gap, and fixing it needs a new extraction source.", "grade": 3}, "centrality": {"reason": "Opens the section on where lessons come from.", "grade": 2}, "level": {"reason": "A data source only sees what was said, a coverage bias in the system's inputs; system-level reasoning.", "grade": 2}}
session_ids: ["562f8231-d95b-4653-aad7-25d755f162a8"]
sources: [{"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L181"}, {"kind": "transcript", "ref": "562f8231-d95b-4653-aad7-25d755f162a8:L201"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L222"}, {"kind": "commit", "ref": "cea6f81"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0070-the-project-is-the-textbook-teach-transferable-lessons-throu.md:L26"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0072-phase-1-starts-with-lessons-extracted-from-code.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0072-phase-1-starts-with-lessons-extracted-from-code.md:L18"}, {"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L3"}]
tags: ["extraction", "sources"]
---

# Lessons in code nobody discussed never reach a transcript

## Explanation

The extractor sees only what was said. With heavy delegation, the gaps sit in code AI wrote that nobody discussed: Claude writes a workout-log endpoint with a transaction, nobody mentions it, and no note ever exists. So reading the code itself moves to the first thing Phase 1 builds. Phase 0 stays transcript-only so it can reach its exit criterion.

## Why it came up

The dev asked whether relabeling notes into three parts was all the new direction needed.
