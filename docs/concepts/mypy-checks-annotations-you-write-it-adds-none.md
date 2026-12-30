---
title: "mypy checks annotations you write; it adds none"
kind: "concept"
category: "Python tooling"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "mypy runs in the gate, not inside any of the 17 entry points.", "grade": 0}, "gap_cost": {"reason": "Dev expects mypy to infer missing types, leaves functions unannotated, and strict mode rejects them on the first run; fixed by adding annotations.", "grade": 1}, "centrality": {"reason": "Opens static typing in tooling; what the type checker does and does not guarantee", "grade": 2}, "level": {"reason": "Static type checker checks written annotations is beginner", "grade": 0}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L132"}, {"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L135-139"}, {"kind": "code", "ref": "6c3f50b:pyproject.toml:L26-28"}]
tags: ["mypy", "typing"]
---

# mypy checks annotations you write; it adds none

## Explanation

`mypy --strict` turns on checks such as `disallow_untyped_defs`, `disallow_any_generics` and `warn_return_any`. The developer writes the annotations; mypy checks them statically, without running code, so a `str` passed where a `Path` is expected fails before any test runs. The Pydantic plugin teaches mypy about model fields and the generated `__init__`.

## Why it came up

Quiz on which checks `mypy --strict` enables.

## Misconception

Thought mypy annotates function arguments and return types; it only checks annotations the developer writes.
