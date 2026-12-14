---
number: 93
title: "Open each chapter and section with a walkthrough of its code"
date: 2026-12-14
status: "accepted"
source: {kind: "commit", ref: "105e251"}
---

# 0093. Open each chapter and section with a walkthrough of its code

## Context

Course prose was planned per concept note, so a reader met concepts and quizzes without first seeing how the code they come from fits together. Like a textbook, the course should teach the core of a feature before quizzing it. A free-standing repo explainer is what the product positions itself against (DESIGN section 1).

## Options considered

- **Chapter and section openings** (chosen): A chapter opens with the why (what the feature does, its ADRs, the modules it touches); a section opens with the how (a module map, each function's job, one traced flow), citing refs where they help.
- **Standalone code walkthrough**: A separate repo explainer next to the course, covering every module whether or not the course teaches it.
- **Concepts only**: Keep prose per concept note; the code appears only inside the notes that cite it.

## Decision

Chapter and section openings

## Tradeoffs

One more generation per chapter and section, fed by the code digest, ADRs and notes. An opening covers only the code its chapter or section teaches, so there is no whole-repo overview.
