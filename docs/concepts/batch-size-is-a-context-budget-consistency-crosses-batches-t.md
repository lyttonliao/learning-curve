---
title: "Batch size is a context budget; consistency crosses batches through disk"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 2
rubric: {"usage": {"reason": "Context only: the cap is in the skill, not an entry point.", "grade": 0}, "gap_cost": {"reason": "Dev runs the whole queue at once; a compaction mid-run loses the categories used and later sessions invent near-duplicates, fixed in review.", "grade": 2}, "centrality": {"reason": "A detail inside the section on running the extraction.", "grade": 1}, "level": {"reason": "Sizing batches to a context budget and carrying state across batches via disk is system-level design.", "grade": 2}}
session_ids: ["4c397b59-1599-4c59-a9a0-25bdc88630ac", "b4f9d23b-05b8-4534-b29d-d5d91eb63f22"]
sources: [{"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L391"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L435"}, {"kind": "transcript", "ref": "b4f9d23b-05b8-4534-b29d-d5d91eb63f22:L529-548"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0065-cap-each-learning-curve-run-at-5-sessions-in-the-skill.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0065-cap-each-learning-curve-run-at-5-sessions-in-the-skill.md:L18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0065-cap-each-learning-curve-run-at-5-sessions-in-the-skill.md:L27"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L31"}, {"kind": "commit", "ref": "22eb029"}]
tags: ["context-window", "batch"]
---

# Batch size is a context budget; consistency crosses batches through disk

## Explanation

Five sessions keep every digest and the categories used so far in one context window, with no compaction mid-run. A compaction would keep staged files but lose which categories the model already used. Later batches need no memory of earlier ones: they read `category:` lines back from notes on disk, which carry any rename made in review.

## Why it came up

Choosing how many queued sessions one run takes; later, a handoff and `/clear` before a 186K-character batch so it would not be compacted midway.
