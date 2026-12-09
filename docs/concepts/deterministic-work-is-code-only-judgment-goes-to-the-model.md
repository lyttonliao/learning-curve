---
title: "Deterministic work is code; only judgment goes to the model"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 12
rubric: {"usage": {"reason": "Every entry point is code the skill calls instead of doing the step itself: 8 of 9.", "grade": 3}, "gap_cost": {"reason": "Dev puts numbering or validation in skill instructions; Claude numbers ADRs inconsistently and spends tokens, fixed by moving the step into a script.", "grade": 2}, "centrality": {"reason": "The core of pipeline design: deciding what code does and what the model does.", "grade": 3}, "level": {"reason": "Splitting deterministic work into code and judgment to the LLM is a system-design tradeoff.", "grade": 2}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722", "03bfbabe-f272-4cb9-9092-6cc7411f5dd5"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L377"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L198"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L251"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L348-355"}]
tags: ["design", "llm"]
---

# Deterministic work is code; only judgment goes to the model

## Explanation

Hooks and scripts cost no tokens; skills are instructions Claude follows. So copying a file, numbering ADRs and validating payloads are code, and deciding whether a passage is a real decision is the skill's job. The same split applies to scores: the LLM answers the rubric questions, and code turns the answers into a number, so reweighting recomputes from stored answers with no new LLM call; only rewording a question forces re-extraction.

## Why it came up

The dev asked for the fundamentals of the module and plugin, and later how to audit and re-tune importance scores.

## Misconception

Thought reordering the importance levels means regenerating; the stored answers stay valid and code recomputes the levels.
