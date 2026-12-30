---
title: "Exclusive-create mode closes the check-then-write race"
kind: "concept"
category: "Writing files safely"
part: "fundamentals"
importance: 15
rubric: {"usage": {"reason": "`adr` and `notes` create files that must not be overwritten: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev checks `exists()` then writes; two sessions writing at once silently overwrite an ADR, lost unless it was committed.", "grade": 3}, "centrality": {"reason": "Core of writing files safely: check-then-act races.", "grade": 3}, "level": {"reason": "Exclusive-create closes a time-of-check-to-time-of-use race; a concurrency concern.", "grade": 2}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e", "f7710491-3143-44c8-b144-6ad569bbbbbd"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L577"}, {"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L587"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L277"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L360"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0012-accept-the-next-number-race-in-the-adr-writer.md:L14-20"}, {"kind": "code", "ref": "6c3f50b:learning_curve/adr.py:L86-89"}, {"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L134"}, {"kind": "code", "ref": "6c3f50b:tests/test_adr.py:L84-91"}]
tags: ["files", "concurrency"]
---

# Exclusive-create mode closes the check-then-write race

## Explanation

`path.open("x")` asks the OS to create the file and fail with `FileExistsError` if it exists, in one call. `if not path.exists(): path.write_text(...)` is two steps, so another process can create the file in between, and the write overwrites it: a time-of-check-to-time-of-use (TOCTOU) race. The test forces a collision by patching `next_number` to return 1 and checks the first file is untouched. A pre-flight check does not replace it: `write_concept` keeps `"x"` after `plan_concept` found the path free.

## Why it came up

Step 2 pre-check: create a file but fail if it exists, as one operation; later, keeping `"x"` after the notes pre-flight.
