---
title: "Test a no-side-effect guarantee by asserting the absence"
kind: "concept"
category: "Testing"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "Only `pytest` runs it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev reorders `main` to create directories first; invalid input leaves empty folders, unnoticed by the exit-code test until someone sees them.", "grade": 2}, "centrality": {"reason": "Opens the section on testing what must not happen.", "grade": 2}, "level": {"reason": "Assert the absence of side effects, not only the exit code; mid-level testing.", "grade": 1}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L702"}, {"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L801"}, {"kind": "code", "ref": "6c3f50b:tests/test_adr.py:L113-122"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L57-59"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L62-68"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L129-131"}]
tags: ["pytest", "testing"]
---

# Test a no-side-effect guarantee by asserting the absence

## Explanation

`test_main_invalid_input_writes_nothing` asserts `not (tmp_path / "docs").exists()`, not only exit code 1. A `main` that created `docs/decisions/` before validating would still return 1, so `== 1` passes while an empty directory is left behind. The absence check pins the guarantee that invalid input writes nothing.

## Why it came up

Quiz on the ADR CLI tests.
