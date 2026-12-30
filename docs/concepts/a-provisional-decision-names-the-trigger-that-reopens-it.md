---
title: "A provisional decision names the trigger that reopens it"
kind: "concept"
category: "Planning and scope"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "`validate` and `adr` enforce a trigger on a provisional Decision: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev records a stopgap with no trigger; nobody revisits it, and it hardens until it blocks a feature, then a module is reworked.", "grade": 2}, "centrality": {"reason": "Opens the section on deferring decisions safely.", "grade": 2}, "level": {"reason": "Deferring a decision with an explicit revisit condition is judgment learned owning a system.", "grade": 2}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:docs/decisions/0052-store-review-verdicts-later-after-the-first-live-review.md:L5-7"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0099-keep-argparse-for-clis-with-subcommands.md:L13"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L130-134"}]
tags: ["adr", "planning"]
---

# A provisional decision names the trigger that reopens it

## Explanation

An ADR with `status: "provisional"` must carry an `upgrade_trigger`: the observable event that reopens it. ADR 0052 deferred storing review verdicts until "the step 6 live run shows which review fields matter". ADR 0006 chose argparse provisionally until a CLI needed subcommands; when `course` and `code` added them, ADR 0099 revisited it and kept argparse. The trigger turns "revisit later" into a check anyone can apply. `Decision` rejects a provisional status with no trigger.

## Why it came up

Several ADRs here are provisional, each with its trigger, and ADR 0099 is one whose trigger fired.
