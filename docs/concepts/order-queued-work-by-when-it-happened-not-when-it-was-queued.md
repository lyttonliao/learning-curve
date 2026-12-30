---
title: "Order queued work by when it happened, not when it was queued"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 4
rubric: {"usage": {"reason": "`course queue`: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev lists by queue order; backfilled sessions are extracted out of order, fixed by a rerun.", "grade": 2}, "centrality": {"reason": "A detail of queue processing.", "grade": 1}, "level": {"reason": "Sort by a key.", "grade": 0}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L152-180"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L79-96"}, {"kind": "commit", "ref": "e3e83fb"}]
tags: ["queue"]
---

# Order queued work by when it happened, not when it was queued

## Explanation

`pending` sorts session ids by the first `timestamp` in each transcript copy, not by queue position. A backfill queues dozens of old sessions in one go, so queue order records only when capture ran. A session whose start time cannot be read raises instead of sorting last, since a guessed position would be silently wrong; a test covers both a missing and a non-ISO timestamp.

## Why it came up

`course queue` lists sessions for extraction; the commit notes a backfill queues every session at once, so queue order says nothing about age.
