---
title: "A compaction summary is model text in a user entry"
kind: "concept"
category: "Pipeline design"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "Only `transcript` filters it: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "The summary stays in the digest; extraction credits the dev with statements and corrections the model wrote, producing wrong notes that are written without anyone noticing.", "grade": 2}, "centrality": {"reason": "A detail of Claude Code's transcript format.", "grade": 1}}
session_ids: ["a58a1084-601e-4cd9-8979-d86f425c460e"]
sources: [{"kind": "transcript", "ref": "a58a1084-601e-4cd9-8979-d86f425c460e:L259-286"}]
tags: ["transcript"]
---

# A compaction summary is model text in a user entry

## Explanation

After a context overflow, Claude Code injects a summary ("This session is being continued from a previous conversation...") as a `user` entry. In one session it was 14,451 characters. Kept, it would attribute model-written text to the dev in a record of what the dev decided; the original messages are in the earlier transcript, which the `derived-from` entry names.

## Why it came up

Identifying the largest entry the clip had cut.
