---
title: "`pytest.raises(match=)` searches the message as a regex"
kind: "concept"
category: "Testing"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "Only `pytest` runs it: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev passes `match=` text with `(` or `.`, unescaped; the test fails or matches the wrong message, seen on the first run.", "grade": 1}, "centrality": {"reason": "A detail inside the section on testing errors.", "grade": 1}, "level": {"reason": "pytest.raises match uses re.search; tool detail.", "grade": 1}}
session_ids: ["9d1f23e0-66b4-4381-b83c-1a23d1541030"]
sources: [{"kind": "transcript", "ref": "9d1f23e0-66b4-4381-b83c-1a23d1541030:L227-241"}]
tags: ["pytest"]
---

# `pytest.raises(match=)` searches the message as a regex

## Explanation

`with pytest.raises(ValidationError, match="reversed"):` asserts that the block raises `ValidationError` and that `re.search("reversed", str(exc))` hits; a substring is enough, and regex characters in `match` need escaping. No raise fails the test with `DID NOT RAISE`; a different exception type, such as `KeyError`, is not caught and fails it too.

## Why it came up

The dev asked how a test with no assert works and what the `with` block checks.

## Misconception

Thought `match` compares the error string exactly; it runs `re.search` on the message.
