---
title: "Reject a model's slip instead of patching it in code"
kind: "concept"
category: "Validating LLM output"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "`validate`, `adr` and `notes` reject such payloads: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "The dev normalizes the bad field in code; a note claiming a session it was not built from is committed and found only on review, then edited by hand.", "grade": 2}, "centrality": {"reason": "Opens the validate-then-retry section of trusting LLM output.", "grade": 2}, "level": {"reason": "Rejecting over repairing untrusted input is learned on the job.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:docs/decisions/0008-reject-reversed-transcript-line-ranges.md:L13-18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0049-notes-rejects-a-concept-whose-session-ids-lack-session.md:L17-18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0049-notes-rejects-a-concept-whose-session-ids-lack-session.md:L26"}]
tags: ["llm-output", "validation"]
---

# Reject a model's slip instead of patching it in code

## Explanation

When model output is wrong but fixable, the CLI could correct it silently or reject it so the model resends. Rejecting keeps the record honest: a reversed range `abc:L30-12` is refused rather than swapped, and a concept whose `session_ids` lack `--session` gets a `session_missing` error rather than having the session appended. A silent fix hides that the model misread its input, and the patched record may still be wrong elsewhere. The model fixes its own payload through the same error-to-retry loop.

## Why it came up

Claude writes refs and `session_ids` and can swap numbers or omit the session it was built from.
