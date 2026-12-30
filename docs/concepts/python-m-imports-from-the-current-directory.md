---
title: "`python -m` imports from the current directory"
kind: "debug"
category: "Python tooling"
part: "tools"
importance: 8
rubric: {"usage": {"reason": "The hook and the skills run every module as `python -m`: 16 of 17 (every entry point but `pytest`).", "grade": 3}, "gap_cost": {"reason": "A test run from the repo passes while the real hook fails on import; the false pass hides the bug until a real session is lost.", "grade": 2}, "centrality": {"reason": "sys.path detail that makes a test falsely pass", "grade": 1}, "level": {"reason": "python -m vs script path changes sys.path; a Python packaging gotcha.", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722", "4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L598"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L1006"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L1131"}, {"kind": "code", "ref": "6c3f50b:hooks/hooks.json:L8"}]
tags: ["python", "testing"]
---

# `python -m` imports from the current directory

## Explanation

`python -m pkg.mod` puts the current directory on `sys.path`; `python pkg/mod.py` puts the script's own folder there instead. Run as a file, `from learning_curve...` fails unless the module imports nothing from the package. And a "bad plugin root" hook test passed only because it ran from the repo directory, so the package imported anyway; rerun such tests from a neutral directory.

## Why it came up

Testing hook failure logging, and the dev asking how to run `course init`.
