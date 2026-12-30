---
number: 104
title: "Users pick topics at the end of the pipeline, not notes"
date: 2026-12-28
status: "accepted"
source: {kind: "commit", ref: "d6f74f8"}
---

# 0104. Users pick topics at the end of the pipeline, not notes

## Context

Note titles come from transcripts, and a user new to the codebase cannot judge them: review stopped after 4 of the categories of 180 notes. Chapters are domains and sections are topics with standard names (e.g. React: reconciliation, lifecycle methods, hooks, context, fetching, state management), which a newcomer can judge. Architecture decisions still shift what the LLM generates, so they stay confirmed one by one.

## Options considered

- **Review notes by category**: The user reviews every note's category before a course is written (ADRs 0064, 0086, 0087).
- **Pick topics before research**: The user picks sections from the outline, and only picked sections are researched and written.
- **Pick topics at the end** (chosen): Every section is written, then the user unchecks the topics they skip; users miss options they never see, and can ask the LLM for more.

## Decision

Pick topics at the end

## Tradeoffs

Notes become internal with no human review; their quality rests on `notes --check` and `/drift`, and a note follows its section's pick.
