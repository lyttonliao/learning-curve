---
title: "A category is a partition; tags carry cross-links"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 4
rubric: {"usage": {"reason": "`notes` requires one `category` per concept: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev allows several categories; counts overstate, drops leave orphans, and sections repeat notes, a rework of category handling.", "grade": 2}, "centrality": {"reason": "A detail inside the section on organising notes.", "grade": 1}, "level": {"reason": "Choosing a partition for categories and tags for cross-links is taxonomy design learned shipping features.", "grade": 1}}
session_ids: ["4c397b59-1599-4c59-a9a0-25bdc88630ac"]
sources: [{"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L222-239"}]
tags: ["taxonomy"]
---

# A category is a partition; tags carry cross-links

## Explanation

Every note lands in exactly one category, because the operations on categories need a partition: a note count per category would double-count, "drop category X" would be ambiguous for a note also in Y, and a course section per category would duplicate prose and quiz questions. Cross-cutting labels go in `tags`: the regex dispatch note sits in "Validating LLM output" with `tags: ["regex"]`. A note that seems to need two categories is two notes.

## Why it came up

The dev asked whether a note built from several sessions should have several categories.
