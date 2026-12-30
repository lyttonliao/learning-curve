---
title: "Patch a name where it is looked up, not where it is defined"
kind: "concept"
category: "Testing"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "Only pytest: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Patching `learning_curve.concept.write_concept`, the race test runs the real writer and sees no conflict; the assertion fails at once and the path is fixed.", "grade": 1}, "centrality": {"reason": "A detail inside faking failures in tests.", "grade": 1}, "level": {"reason": "Where to patch is a mocking gotcha that trips mid-level engineers.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:tests/test_notes.py:L137-154"}, {"kind": "code", "ref": "6c3f50b:tests/test_adr.py:L84-91"}, {"kind": "code", "ref": "6c3f50b:learning_curve/notes.py:L12"}]
tags: ["pytest", "mocking"]
---

# Patch a name where it is looked up, not where it is defined

## Explanation

`from learning_curve.concept import write_concept` binds a second name in `learning_curve.notes`. `monkeypatch.setattr("learning_curve.notes.write_concept", fake)` replaces the name `main` calls; patching `learning_curve.concept.write_concept` would leave notes' binding untouched and run the real writer. In `adr`, `write_adr` looks up `next_number` as a module global at call time, so patching `learning_curve.adr.next_number` forces the collision a race would cause.

## Why it came up

Two tests force races that cannot happen on demand: one writes a taken note between pre-flight and write, one makes `next_number` return a used number; both patch the module that calls the function.
