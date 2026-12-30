---
title: "Pydantic's `pattern` searches, so anchor it"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 9
rubric: {"usage": {"reason": "`pattern` fields (`Slug`, `status`) validate in `adr` and `notes`: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev drops the anchors; `../secrets` passes as a slug and the writer opens a path outside `docs/concepts/`, a traversal hole nothing reports.", "grade": 3}, "centrality": {"reason": "A detail inside the section on field constraints.", "grade": 1}, "level": {"reason": "Anchoring a validation regex (search vs full match) is a mid-level gotcha.", "grade": 1}}
session_ids: ["ab791f4a-3336-4b30-b1cf-3b5673dfb643"]
sources: [{"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L148-153"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L17-20"}]
tags: ["pydantic", "regex", "security"]
---

# Pydantic's `pattern` searches, so anchor it

## Explanation

`Field(pattern=...)` uses search semantics: the pattern may match anywhere in the string. Without `^` and `$`, `[a-z0-9]+(?:-[a-z0-9]+)*` accepts `../secrets` because `secrets` matches inside it. Anchoring both ends makes it a full match, like `re.fullmatch`.

## Why it came up

The dev asked how the slug regex rejects the two test cases.
