---
title: "Supersede an ADR by its status; never edit its text"
kind: "concept"
category: "Planning and scope"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`adr` writes the status line: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "A replaced ADR still reads as in force; someone follows a reversed decision until it is noticed, then a status edit fixes it.", "grade": 2}, "centrality": {"reason": "Opens the section on keeping a decision log.", "grade": 2}, "level": {"reason": "Append-only ADR supersession is mid-level practice", "grade": 1}}
session_ids: ["83c2eeb8-1d37-4c3f-be80-5d0dc6b33e3d", "b4f9d23b-05b8-4534-b29d-d5d91eb63f22"]
sources: [{"kind": "transcript", "ref": "83c2eeb8-1d37-4c3f-be80-5d0dc6b33e3d:L393-398"}, {"kind": "transcript", "ref": "83c2eeb8-1d37-4c3f-be80-5d0dc6b33e3d:L487"}, {"kind": "transcript", "ref": "b4f9d23b-05b8-4534-b29d-d5d91eb63f22:L421"}, {"kind": "transcript", "ref": "b4f9d23b-05b8-4534-b29d-d5d91eb63f22:L483"}]
tags: ["adr", "documentation"]
---

# Supersede an ADR by its status; never edit its text

## Explanation

An ADR log is append-only: once written, a decision is a historical record. When a later decision replaces it, only the old ADR's `status` changes, from `accepted` to `superseded-by-NNNN`, pointing at the new one. ADR 0023 (a 2,000-character head-only cap) was superseded by 0029 (an 8,000-character head+tail guard); without the mark, a reader would think the old cap still applies. History stays, and the current decision is one link away.

## Why it came up

The dev asked what superseding 0023 and 0017 means; later, marking ADR 0056 `superseded-by-0064`, with the status naming the ADR that replaces it.
