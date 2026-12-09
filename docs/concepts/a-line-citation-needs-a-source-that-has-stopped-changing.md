---
title: "A line citation needs a source that has stopped changing"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 6
rubric: {"usage": {"reason": "`validate` and `adr` need the archived copy for transcript refs: 2 of 9.", "grade": 2}, "gap_cost": {"reason": "Dev cites the live session; the decision skill cannot validate any decision until the session ends, a rework of the skill.", "grade": 2}, "centrality": {"reason": "A detail inside the section on citations.", "grade": 1}, "level": {"reason": "A citation needs an immutable source; referencing mutable data is a data-integrity concern.", "grade": 2}}
session_ids: ["e695e8d2-658f-462a-aa15-2109d7e5a255"]
sources: [{"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L343-358"}]
tags: ["citations", "transcripts"]
---

# A line citation needs a source that has stopped changing

## Explanation

A live session's transcript keeps growing, and `.course/transcripts/<id>.jsonl` only exists once the SessionEnd hook copies it. So a ref into the current session has nothing fixed to point at, and `--session` fails with `io_error`. Line refs are made only into archived sessions; the `decision` skill cites a PR or commit or waits for `/learning-curve`.

## Why it came up

The new `--session` check broke the decision skill's `${CLAUDE_SESSION_ID}:L1` ref.
