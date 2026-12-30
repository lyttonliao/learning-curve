---
title: "A line citation pins a version that cannot move; drift is checked against HEAD"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 6
rubric: {"usage": {"reason": "`validate` and `adr` need the archived copy for transcript refs: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev cites the live session; the decision skill cannot validate any decision until the session ends, a rework of the skill.", "grade": 2}, "centrality": {"reason": "A detail inside the section on citations.", "grade": 1}, "level": {"reason": "A citation needs an immutable source; referencing mutable data is a data-integrity concern.", "grade": 2}}
session_ids: ["e695e8d2-658f-462a-aa15-2109d7e5a255"]
sources: [{"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L343-358"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0010-l12-cites-one-line-not-line-12-to-the-end.md:L26"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L87"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0059-the-decision-skill-cites-only-a-pr-or-commit-never-the-live.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0059-the-decision-skill-cites-only-a-pr-or-commit-never-the-live.md:L27"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0090-pin-a-code-ref-to-a-commit.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0090-pin-a-code-ref-to-a-commit.md:L17-18"}, {"kind": "code", "ref": "6c3f50b:skills/decision/SKILL.md:L23"}, {"kind": "code", "ref": "6c3f50b:skills/drift/SKILL.md:L18"}, {"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L20"}, {"kind": "commit", "ref": "5cd12f1"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L194-206"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L41-55"}]
tags: ["citations", "transcripts"]
---

# A line citation pins a version that cannot move; drift is checked against HEAD

## Explanation

Code refs pin a commit, and `code drift` reports when HEAD has moved. The transcript copy in `.course/transcripts/<id>.jsonl` is append-only, so cited line numbers survive later copies. A ref into the live session fails with `io_error` because its copy does not exist until the SessionEnd hook runs. So the `decision` skill cites a PR or commit, or waits for `/learning-curve`.

## Why it came up

The new `--session` check broke the decision skill's `${CLAUDE_SESSION_ID}:L1` ref.
