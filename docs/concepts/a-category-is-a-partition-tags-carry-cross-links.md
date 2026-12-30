---
title: "A category is a partition; tags carry cross-links"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 6
rubric: {"usage": {"reason": "`notes` requires one `category` per concept and `course list` groups by it: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev allows several categories; counts overstate, drops leave orphans, and sections repeat notes, a rework of category handling.", "grade": 2}, "centrality": {"reason": "A detail inside the section on organising notes.", "grade": 1}, "level": {"reason": "Choosing a partition for categories and tags for cross-links is taxonomy design learned shipping features.", "grade": 1}}
session_ids: ["4c397b59-1599-4c59-a9a0-25bdc88630ac"]
sources: [{"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L222-239"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L61-69"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0062-one-category-per-note-cross-cutting-labels-go-in-tags.md:L18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0062-one-category-per-note-cross-cutting-labels-go-in-tags.md:L26"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L177"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L183"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L65"}]
tags: ["taxonomy"]
---

# A category is a partition; tags carry cross-links

## Explanation

Every note lands in exactly one category, because the operations on categories need a partition: a note count per category would double-count, "drop category X" would be ambiguous for a note also in Y, and a course section per category would duplicate prose and quiz questions. Cross-cutting labels go in `tags`: the regex dispatch note sits in "Validating LLM output" with `tags: ["regex"]`. A note that seems to need two categories is two notes.

## Why it came up

The dev asked whether a note built from several sessions should have several categories.
