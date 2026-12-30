---
title: "A lockfile pins what the manifest only declares"
kind: "concept"
category: "Python tooling"
part: "fundamentals"
importance: 12
rubric: {"usage": {"reason": "Every entry point runs through `uv run`, which syncs to the lock: 17 of 17.", "grade": 3}, "gap_cost": {"reason": "Dev leaves `uv.lock` out of git; plugin users resolve newer dependencies and hit a bug the dev cannot reproduce, fixed by committing the lock.", "grade": 2}, "centrality": {"reason": "Core of Python tooling: reproducible dependency resolution.", "grade": 3}, "level": {"reason": "Lockfile vs manifest and reproducible installs are learned shipping on a team.", "grade": 1}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L132"}, {"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L135-139"}, {"kind": "code", "ref": "6c3f50b:pyproject.toml:L5-7"}, {"kind": "code", "ref": "6c3f50b:pyproject.toml:L13-18"}]
tags: ["uv", "dependencies"]
---

# A lockfile pins what the manifest only declares

## Explanation

`pyproject.toml` holds intent as version ranges (`pydantic>=2`); `uv.lock` holds the resolved result: exact versions and hashes for every transitive dependency. Committing the lock makes a laptop, CI and a plugin user install the same bytes, and the hashes detect a tampered or swapped package. `uv run` syncs `.venv` to the lock before running.

## Why it came up

Quiz on what `uv.lock` guarantees that `pyproject.toml` does not.
