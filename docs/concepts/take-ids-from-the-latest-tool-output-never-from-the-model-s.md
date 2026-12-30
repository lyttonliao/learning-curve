---
title: "Take ids from the latest tool output, never from the model's memory"
kind: "concept"
category: "Validating LLM output"
part: "project"
importance: 3
rubric: {"usage": {"reason": "`course check` and `course uncheck` validate the slugs the model passes: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "The model types a slug from memory; the call fails and saves nothing, fixed at once by listing again.", "grade": 1}, "centrality": {"reason": "A detail inside the section on trusting the model's identifiers.", "grade": 1}, "level": {"reason": "Treat model-supplied identifiers as untrusted input and copy them from tool output; learned shipping LLM features.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:skills/select/SKILL.md:L35-36"}, {"kind": "code", "ref": "6c3f50b:skills/select/SKILL.md:L18"}]
tags: ["llm", "hallucination", "identifiers"]
---

# Take ids from the latest tool output, never from the model's memory

## Explanation

A model asked to act on items by id can type one from memory that is stale or invented. The select skill takes slugs only from the latest `course list` output, and `course check` / `course uncheck` reject a call with any unknown slug and save nothing, so a bad id costs one re-list and retry, never a half-applied change. State the CLI owns, such as `.course/selection.json`, is changed only through the CLI, which keeps a slug in only one of its two lists.

## Why it came up

The select skill applies the user's picks by slug, and an unknown slug fails the whole call.
