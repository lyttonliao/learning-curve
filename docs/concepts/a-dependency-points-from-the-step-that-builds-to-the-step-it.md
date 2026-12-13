---
title: "A dependency points from the step that builds to the step it builds on"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "`validate` and `adr` share `load_decision`; `notes` uses `session_markers` from `cli`: 3 of 9.", "grade": 2}, "gap_cost": {"reason": "Dev has `validate` import from `adr`; a later reverse import raises `ImportError` from a partly initialised module, fixed by moving the helper.", "grade": 1}, "centrality": {"reason": "Opens the section on module structure: which module may import which.", "grade": 2}, "level": {"reason": "Dependency direction and avoiding import cycles via leaf modules is learned structuring real code.", "grade": 1}}
session_ids: ["e695e8d2-658f-462a-aa15-2109d7e5a255", "4c397b59-1599-4c59-a9a0-25bdc88630ac"]
sources: [{"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L178"}, {"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L307"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L298"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L326-338"}]
tags: ["python", "imports"]
---

# A dependency points from the step that builds to the step it builds on

## Explanation

`adr` imports `load_decision` from `validate`, never the reverse: writing an ADR builds on validating a Decision. Shared helpers live in leaf modules (`text.py`, `course`, `transcript`) that import nothing from the package. A cycle fails at load: Python registers `concept` in `sys.modules` before running it, so an `adr` that imports back mid-load gets a partly initialised module and `ImportError: cannot import name 'plan_concept'`.

## Why it came up

Wiring `--session` into `validate` and `adr` through one loader; later, moving `slugify` and `yaml_str` out of `adr.py` and a quiz on what a cycle would do.

## Misconception

Thought Python would find both modules through the path and load them; lookup succeeds, but the second import gets the half-run first module and fails.
