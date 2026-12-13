---
title: "An ignored directory never reaches the repo"
kind: "debug"
category: "Git"
part: "tools"
importance: 6
rubric: {"usage": {"reason": "`adr` and `notes` write under `docs/`: 2 of 9.", "grade": 2}, "gap_cost": {"reason": "ADRs are written but never committed; a clone or new machine silently lacks them, found only by noticing `git status` never lists them, then fixed by removing the line and committing.", "grade": 2}, "centrality": {"reason": "A Git detail a missing file reveals.", "grade": 1}, "level": {"reason": "An ignored directory is not committed; basic git.", "grade": 0}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L217"}]
tags: ["git"]
---

# An ignored directory never reaches the repo

## Explanation

`.gitignore` had `/docs`, which ignored `docs/phase-0-guide.md` and every ADR the writer puts in `docs/decisions/`. Phase 0's exit criterion needs those ADRs committed. The files exist locally, so nothing fails until someone clones the repo.

## Why it came up

Found while scaffolding the project skeleton.
