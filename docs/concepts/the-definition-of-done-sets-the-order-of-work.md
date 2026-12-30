---
title: "The definition of done sets the order of work"
kind: "tradeoff"
category: "Planning and scope"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Context only: it orders work, no entry point runs through it.", "grade": 0}, "gap_cost": {"reason": "Dev builds chapter tooling first; Phase 1 replaces it and the module is reworked or thrown away.", "grade": 2}, "centrality": {"reason": "Opens the section on scoping AI-assisted work.", "grade": 2}, "level": {"reason": "Order work by the definition of done and skip stopgaps; scoping habit.", "grade": 1}}
session_ids: ["4c397b59-1599-4c59-a9a0-25bdc88630ac"]
sources: [{"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L89"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L145"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0060-write-real-notes-before-building-chapter-labels-and-the-lear.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0060-write-real-notes-before-building-chapter-labels-and-the-lear.md:L18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0060-write-real-notes-before-building-chapter-labels-and-the-lear.md:L26"}]
tags: ["scope", "planning"]
---

# The definition of done sets the order of work

## Explanation

Phase 0's exit criterion is "notes written through the skill". `course chapter`, `chapters.json` and `course path` do not move toward it, and `chapters.json` is a stopgap Phase 1 detection replaces. Building a stopgap before the thing it stands in for spends effort that may be thrown away before you know it is needed. So the rerun that writes notes comes first.

## Why it came up

A whole-codebase review found zero notes written after about 65 commits.
