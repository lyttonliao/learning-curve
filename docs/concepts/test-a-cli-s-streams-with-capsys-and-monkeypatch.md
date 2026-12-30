---
title: "Test a CLI's streams with `capsys` and `monkeypatch`"
kind: "concept"
category: "Testing"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "Only `pytest` runs it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "The stdin test passes a file path, so it passes without ever exercising stdin; the untested branch breaks unnoticed until a real pipe fails.", "grade": 2}, "centrality": {"reason": "Fixture mechanics detail for CLI tests", "grade": 1}, "level": {"reason": "capsys and monkeypatch for CLI streams; mid-level pytest.", "grade": 1}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L376-389"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L396-406"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L73-80"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L159-179"}, {"kind": "code", "ref": "6c3f50b:tests/test_validate.py:L14-17"}, {"kind": "code", "ref": "6c3f50b:tests/test_validate.py:L37-44"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L144-172"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L114-116"}]
tags: ["pytest", "fixtures"]
---

# Test a CLI's streams with `capsys` and `monkeypatch`

## Explanation

`capsys` swaps `sys.stdout` and `sys.stderr` for in-memory buffers; `capsys.readouterr().out` returns what `print` wrote. It does not touch stdin: `monkeypatch.setattr("sys.stdin", io.StringIO(text))` fakes it and is restored after the test. `argv` holds what you would type after the command, such as a file path, not the payload. An empty `argv` steers `main` into the stdin branch; passing a path would leave the fake stdin unread.

## Why it came up

Writing the `validate` CLI tests chunk by chunk.

## Misconception

Thought `argv` held the decisions themselves; it holds arguments such as the path of the file that contains the decision.
