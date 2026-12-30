---
title: "Fail loudly on what you write to disk; skip bad input to a throwaway view"
kind: "tradeoff"
category: "Pipeline design"
part: "fundamentals"
importance: 12
rubric: {"usage": {"reason": "Skipping runs in `transcript`; rejecting runs in `validate`, `adr` and `notes`: 4 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev makes `notes` skip a bad concept the way the digest skips a bad line; wrong or missing notes land on disk with no error, and nothing flags them later.", "grade": 3}, "centrality": {"reason": "Opens the section on where a pipeline fails loudly.", "grade": 2}, "level": {"reason": "Reject bad input that would be persisted, skip it when only read; failure handling by cost.", "grade": 2}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L175-190"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0027-skip-only-malformed-jsonl-lines-in-the-digest-crash-on-other.md:L27"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L1"}, {"kind": "code", "ref": "6c3f50b:learning_curve/validate.py:L49-52"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L50-55"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L127-145"}]
tags: ["validation", "errors"]
---

# Fail loudly on what you write to disk; skip bad input to a throwaway view

## Explanation

Failure handling follows what a bad input would cost. `validate` guards records written to disk: a bad `Decision` becomes a permanent wrong ADR, so it rejects loudly. The digest is a throwaway input view for the LLM: a malformed line costs one entry and later `L<n>` refs stay valid, so it skips. Example: skip a torn transcript line, but never write a concept whose refs fail.

## Why it came up

Quiz on why a silent skip is fine for the digest but not for `validate`.

## Misconception

Thought the digest is passed into `validate`; it goes to the LLM, and `validate` checks the LLM's draft before it is written.
