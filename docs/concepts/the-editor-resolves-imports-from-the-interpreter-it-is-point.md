---
title: "The editor resolves imports from the interpreter it is pointed at"
kind: "debug"
category: "Python tooling"
part: "tools"
importance: 0
rubric: {"usage": {"reason": "Context only: the editor setting runs in no entry point.", "grade": 0}, "gap_cost": {"reason": "Dev opens the repo with the wrong interpreter; every pydantic import shows as an error at once, fixed by one setting.", "grade": 1}, "centrality": {"reason": "A footnote: editor setup AI gets right once told the venv path.", "grade": 0}, "level": {"reason": "Selecting the project's virtualenv in the editor is first-months knowledge.", "grade": 0}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:.vscode/settings.json:L1-3"}, {"kind": "commit", "ref": "36ca160"}]
tags: ["vscode", "virtualenv"]
---

# The editor resolves imports from the interpreter it is pointed at

## Explanation

An editor's language server type-checks against one Python interpreter and its installed packages. Pointed at a system Python, it marks `pydantic` and `pytest` imports unresolved though `uv run` works, because uv installs them into the project's `.venv`. `.vscode/settings.json` sets `python.defaultInterpreterPath` to `${workspaceFolder}/.venv/bin/python`, so the editor sees what the gate sees.

## Why it came up

Pylance used Homebrew Python, which has neither pydantic nor pytest, so the setting now points at the project's `.venv`.
