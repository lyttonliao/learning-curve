---
number: 95
title: "Teach each topic in general, then show how the repo implements it"
date: 2026-12-17
status: "accepted"
source: {kind: "commit", ref: "04100c1"}
---

# 0095. Teach each topic in general, then show how the repo implements it

## Context

Chapters shaped to this repo's own structure (data-flow, plugin-anatomy) taught the code but not the domain behind it. A dev needs the domain, such as how Claude Code plugins are built or how Pydantic validates, to keep building; the repo shows only one way to apply it.

## Options considered

- **Repo-shaped chapters**: The codebase's high-level concepts, with its ADRs and code (ADR 0094).
- **Topic-first chapters** (chosen): One domain or technology per chapter, its concepts taught in general from cited sources, then an In this repo part with code refs and ADRs; a capstone chapter covers how the app fits together.

## Decision

Topic-first chapters

## Tradeoffs

General content cannot be checked against code or transcripts: it rests on external sources that change, needs a new doc source kind, and its claims are checked less strictly. The course grows, since it covers parts of a topic the repo does not use.
