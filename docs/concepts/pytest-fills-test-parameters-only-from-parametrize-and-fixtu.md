---
title: "pytest fills test parameters only from parametrize and fixtures"
kind: "concept"
category: "Testing"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "Only `pytest` runs it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev names a helper `test_check`; pytest collects it and errors on its parameter, seen on the first run and fixed by renaming.", "grade": 1}, "centrality": {"reason": "A detail inside the section on pytest mechanics.", "grade": 1}, "level": {"reason": "pytest fills parameters from parametrize and fixtures; beginner pytest.", "grade": 0}}
session_ids: ["9d1f23e0-66b4-4381-b83c-1a23d1541030"]
sources: [{"kind": "transcript", "ref": "9d1f23e0-66b4-4381-b83c-1a23d1541030:L227-262"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L62-63"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L222-226"}, {"kind": "code", "ref": "6c3f50b:tests/test_text.py:L6-19"}]
tags: ["pytest"]
---

# pytest fills test parameters only from parametrize and fixtures

## Explanation

pytest collects only functions named `test_*`. It fills their parameters from two sources: `@pytest.mark.parametrize`, and fixtures, functions marked `@pytest.fixture` and injected by argument name, such as `tmp_path`. A parameter with neither fails with `fixture 'x' not found`. Module constants like `CONCEPT_GOOD` are not fixtures, and a helper such as `failing(payload)` must not be named `test_*`.

## Why it came up

The dev asked how tests with module-level data and helper parameters get their values.

## Misconception

Called module constants fixtures; a fixture is a function pytest injects by argument name.
