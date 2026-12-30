---
title: "Pre-flight predicts all-or-nothing; only rollback guarantees it"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "Only `notes` plans every concept before writing: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev writes as it validates; a bad concept 2 leaves concept 1 on disk, and the rerun fails on concept 1's own slug until someone deletes the file by hand.", "grade": 2}, "centrality": {"reason": "Opens the section on batch writes: check everything, then write.", "grade": 2}, "level": {"reason": "Pre-flight checks predict all-or-nothing but only rollback guarantees it; data-safety tradeoff.", "grade": 2}}
session_ids: ["f7710491-3143-44c8-b144-6ad569bbbbbd", "9b32ddf7-040f-498f-b40c-713ee06a51dd", "83c2eeb8-1d37-4c3f-be80-5d0dc6b33e3d"]
sources: [{"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L277"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L379-399"}, {"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L258-286"}, {"kind": "transcript", "ref": "83c2eeb8-1d37-4c3f-be80-5d0dc6b33e3d:L12"}, {"kind": "transcript", "ref": "83c2eeb8-1d37-4c3f-be80-5d0dc6b33e3d:L77"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0050-a-pre-flight-pass-makes-a-notes-payload-all-or-nothing-not-a.md:L17-18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0050-a-pre-flight-pass-makes-a-notes-payload-all-or-nothing-not-a.md:L26"}, {"kind": "code", "ref": "6c3f50b:learning_curve/notes.py:L48-75"}, {"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L85-92"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L123"}, {"kind": "code", "ref": "6c3f50b:skills/learning-curve/SKILL.md:L128"}]
tags: ["files", "atomicity", "transactions"]
---

# Pre-flight predicts all-or-nothing; only rollback guarantees it

## Explanation

Pre-flight runs every check that could fail a batch before the first write. `notes` splits `write_concept` into `plan_concept` (checks, returns path and text, writes nothing) and the write, then plans all concepts first. A transaction guarantees all-or-nothing because it can roll back; pre-flight only predicts it. A check can go stale before the write (TOCTOU), and a full disk on write 2 leaves write 1 on disk. True atomicity needs undo: temp files plus `os.replace`, or git staging.

## Why it came up

A payload `[A, B]` with B's slug taken wrote A and became impossible to rerun; the dev asked for pre-flight in broader context; later, a quiz on why the write re-checks after `notes --check`; later, moving every check ahead of the ADR writes in SKILL.md step 6.

## Misconception

Thought the write re-checks because a re-extraction could change the digest between `--check` and the write; the transcript copy is fixed, and what changes is disk (another session's note, a hand edit).
