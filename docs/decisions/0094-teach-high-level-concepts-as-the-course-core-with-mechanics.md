---
number: 94
title: "Teach high-level concepts as the course core, with mechanics as footnotes"
date: 2026-12-15
status: "superseded-by-0095"
source: {kind: "commit", ref: "d960e08"}
---

# 0094. Teach high-level concepts as the course core, with mechanics as footnotes

## Context

The step 6 eval of code-lessons kept 6 of 11 notes; the 5 dropped were mechanics (groupby adjacency, a negated sort key, git show vs cat-file blob), true but not how the code works. The course focused too heavily on fine-grained concept notes. It should let a dev understand and rebuild the codebase: the data flow, model design, tests, plugin anatomy, which module owns what, and the ADRs.

## Options considered

- **Fine-grained concept notes**: One note per concept the code uses, as code-lessons stages now; notes are the focal point of the course.
- **High-level concepts in chapters** (chosen): Group related concepts into chapters on the overall design; mechanics are footnotes under the concept they serve.

## Decision

High-level concepts in chapters

## Tradeoffs

Trades depth on how each piece of code works for the overall design: fine-grained notes become supplementary, so a mechanic is learned only when it bites, and whole-codebase chapters move the course closer to a snapshot explainer, leaving teaching along the way as what sets it apart.
