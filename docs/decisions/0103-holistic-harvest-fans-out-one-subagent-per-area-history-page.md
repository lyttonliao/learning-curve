---
number: 103
title: "Holistic harvest fans out one subagent per area; history pages, unfiltered"
date: 2026-12-22
status: "accepted"
source: {kind: "commit", ref: "0b67b9c"}
---

# 0103. Holistic harvest fans out one subagent per area; history pages, unfiltered

## Context

ADR 0102 filtered an area's commit messages once they passed the 100,000-char digest cap, by bodies, reverts, renames, dependency changes and churn. Two of those rules need a manifest list and a churn number, and any filter can drop a terse commit that mattered. The same cap limits code files, so no single agent reads a large repo's code either. This repo's largest area is 17,658 chars of messages, so the filter would never run here.

## Options considered

- **Filter past the cap**: ADR 0102: keep signal commits, drop one-line housekeeping, in one read per area.
- **Reject past the cap**: Ask for narrower paths; fails for one file whose own history passes the cap.
- **Subagent per area, history paged** (chosen): One subagent per area reads its code and every page of its history, split at commit boundaries under the cap, and stages candidate notes; the main agent pools, merges and ranks them.

## Decision

Subagent per area, history paged

## Tradeoffs

Each subagent starts cold, so cost grows with the number of areas, and merging candidates across subagents (open question on concept merging) becomes load-bearing.
