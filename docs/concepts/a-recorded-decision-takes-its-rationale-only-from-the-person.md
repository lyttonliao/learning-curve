---
title: "A recorded decision takes its rationale only from the person who made it"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 6
rubric: {"usage": {"reason": "Context only: the rule lives in the skill prompt; `validate` and `adr` only check the payload's shape.", "grade": 0}, "gap_cost": {"reason": "Claude fills in options the user never weighed; the ADR reads as a real decision and is cited later as fact, unnoticed until someone asks who chose it.", "grade": 3}, "centrality": {"reason": "Opens the section on where a decision record's content may come from.", "grade": 2}, "level": {"reason": "Provenance of a recorded rationale and an LLM's urge to complete fields is learned owning a system.", "grade": 2}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:skills/decision/SKILL.md:L10"}, {"kind": "code", "ref": "6c3f50b:skills/decision/SKILL.md:L18"}, {"kind": "code", "ref": "6c3f50b:skills/decision/SKILL.md:L36"}, {"kind": "commit", "ref": "eafa06f"}]
tags: ["adr", "provenance", "llm"]
---

# A recorded decision takes its rationale only from the person who made it

## Explanation

The `decision` skill writes an ADR from what the user states: options, tradeoffs and an upgrade trigger the user did not give are never filled in, and a suggestion is labelled and used only once the user accepts it. It settles the source (a PR or commit) first, so a user with none stops before filling in every field. A model asked to complete a record will otherwise supply a plausible rationale nobody held, and the ADR log then records it as history.

## Why it came up

The `decision` skill records decisions made outside the session's transcript, so the user is its only source.
