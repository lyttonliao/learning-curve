---
number: 36
title: "The LLM answers rubric questions; code computes importance"
date: 2026-11-27
status: "superseded-by-0076"
source: {kind: "transcript", ref: "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L233-254"}
---

# 0036. The LLM answers rubric questions; code computes importance

## Context

The spike's importance scores mixed what a note teaches with how often the dev struggled, and the dev wanted scores that can be audited and re-tuned without new LLM calls.

## Options considered

- **Code-only rules**: Score from checkable facts alone; cannot tell core from mechanism.
- **Holistic 1-4 grade**: The LLM picks a level; scales drift and close calls are inconsistent.
- **Yes/no questions, code orders them** (chosen): The LLM answers ordered yes/no questions, each with a reason first; code applies first-yes-wins.
- **Separate grading call**: A second call grades all notes side by side; about 40% more tokens.
- **Majority of three**: Grade three times; kept for evals.

## Decision

Yes/no questions, code orders them

## Tradeoffs

Reordering levels or weights is a code change with no LLM call; rewording a question forces re-extraction. Judgment stays in the extraction call, with no second call.
