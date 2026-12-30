---
title: "`tmp_path` isolates tests that write files"
kind: "concept"
category: "Testing"
part: "tools"
importance: 6
rubric: {"usage": {"reason": "Only `pytest` runs it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Tests write into the real `docs/decisions/` and pass or fail by order; found as a flaky run and fixed by moving every file test to `tmp_path`.", "grade": 2}, "centrality": {"reason": "Test isolation and order independence; a section several fixtures hang from", "grade": 2}, "level": {"reason": "tmp_path test isolation is beginner pytest", "grade": 0}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L135-139"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L15-31"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L33-38"}, {"kind": "code", "ref": "6c3f50b:tests/test_adr.py:L14-32"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L14-20"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L28-35"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L23-33"}]
tags: ["pytest", "fixtures"]
---

# `tmp_path` isolates tests that write files

## Explanation

`tmp_path` gives each test a fresh empty directory. Without it, the ADR writer and queue tests would write into the real `docs/decisions/`, share state (a test expecting `0001-foo.md` fails once another test created it) and depend on test order. Seed it per test: create `0001-a.md` and `0002-b.md`, then assert the next number is 3. Wrap it in your own fixture when several tests need the same layout.

## Why it came up

The dev did not see why `tmp_path` was recommended for the ADR writer and queue tests.
