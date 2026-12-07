---
number: 43
title: "Write the extraction prompt inside the skill, not a separate prompt file"
date: 2026-11-29
status: "accepted"
source: {kind: "transcript", ref: "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L62-96"}
---

# 0043. Write the extraction prompt inside the skill, not a separate prompt file

## Context

Sub-item 4 adds the merge rule, the app's purpose and one example per level to the extraction prompt; the repo has no prompt file, and the plan puts the prompt in the step 5 skills.

## Options considered

- **Fold into the skill** (chosen): Write the prompt next to the skill that sends it.
- **prompts/extract.md now**: Lock the golden examples down while the rubric is fresh; the skill references the file.

## Decision

Fold into the skill

## Tradeoffs

No orphan file to keep in sync; the golden examples wait until step 5.
