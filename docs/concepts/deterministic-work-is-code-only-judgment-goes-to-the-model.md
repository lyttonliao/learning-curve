---
title: "Deterministic work is code; only judgment goes to the model"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 12
rubric: {"usage": {"reason": "Every entry point is code the skills call instead of doing the step themselves: 16 of 17 (every entry point but `pytest`).", "grade": 3}, "gap_cost": {"reason": "Dev puts numbering or validation in skill instructions; Claude numbers ADRs inconsistently and spends tokens, fixed by moving the step into a script.", "grade": 2}, "centrality": {"reason": "The core of pipeline design: deciding what code does and what the model does.", "grade": 3}, "level": {"reason": "Splitting deterministic work into code and judgment to the LLM is a system-design tradeoff.", "grade": 2}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722", "03bfbabe-f272-4cb9-9092-6cc7411f5dd5"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L377"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L198"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L251"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L348-355"}, {"kind": "commit", "ref": "f7309ee"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L177-200"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0036-the-llm-answers-rubric-questions-code-computes-importance.md:L19"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L124"}, {"kind": "code", "ref": "6c3f50b:README.md:L41"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0092-drift-review-code-gathers-the-diff-the-model-judges-the-less.md:L17"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0092-drift-review-code-gathers-the-diff-the-model-judges-the-less.md:L26"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0073-quiz-readiness-is-a-code-threshold-announced-at-sessionstart.md:L18"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L160-163"}, {"kind": "commit", "ref": "8b1f31b"}, {"kind": "code", "ref": "6c3f50b:skills/drift/SKILL.md:L10"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L95"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L194-214"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L8"}]
tags: ["design", "llm"]
---

# Deterministic work is code; only judgment goes to the model

## Explanation

Hooks and scripts cost no tokens; skills are instructions Claude follows. So copying a file, numbering ADRs and validating payloads are code, and deciding whether a passage is a real decision is the skill's job. The same split applies to scores: the LLM answers the rubric questions, and code turns the answers into a number, so reweighting recomputes from stored answers with no new LLM call; only rewording a question forces re-extraction.

## Why it came up

The dev asked for the fundamentals of the module and plugin, and later how to audit and re-tune importance scores.

## Misconception

Thought reordering the importance levels means regenerating; the stored answers stay valid and code recomputes the levels.
