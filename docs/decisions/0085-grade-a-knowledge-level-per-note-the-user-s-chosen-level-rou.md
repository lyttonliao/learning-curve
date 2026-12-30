---
number: 85
title: "Grade a knowledge level per note; the user's chosen level routes it"
date: 2026-12-08
status: "superseded-by-0105"
source: {kind: "commit", ref: "0cc22f7"}
upgrade_trigger: "Blind graders split on level as often as they did on gap_cost before its anchors were fixed, or the dev's own level labels disagree with the grades."
---

# 0085. Grade a knowledge level per note; the user's chosen level routes it

## Context

Importance measures what a gap would cost, not whether the audience has the gap. In grader run 5 every source gave "A negative test must assert why it failed" importance 8; the dev ranked it last as too obvious for a senior. A course that quizzes below its reader's level loses the reader. A beginner still needs the same note.

## Options considered

- **Filter at extraction**: Do not write notes below a fixed bar.
- **Tailor notes per user**: Extract or rewrite notes for each user's level.
- **Level grade plus user setting** (chosen): The LLM grades a user-independent level 0-3 per note; the user picks beginner, mid, senior or staff+ in course config; code routes notes below it to an opt-in basics list.

## Decision

Level grade plus user setting

## Tradeoffs

One more grade per note to calibrate and check with blind graders. The grade describes the typical engineer at a level, not this user; Phase 2 placement corrects it from quiz answers. Question and prose generation must take the user's level as input.

## Upgrade trigger

Blind graders split on level as often as they did on gap_cost before its anchors were fixed, or the dev's own level labels disagree with the grades.
