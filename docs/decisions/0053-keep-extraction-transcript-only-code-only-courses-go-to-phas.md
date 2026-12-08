---
number: 53
title: "Keep extraction transcript-only; code-only courses go to Phase 1"
date: 2026-12-01
status: "provisional"
source: {kind: "transcript", ref: "9b32ddf7-040f-498f-b40c-713ee06a51dd:L96-116"}
upgrade_trigger: "Phase 1, once the transcript path has had a live run."
---

# 0053. Keep extraction transcript-only; code-only courses go to Phase 1

## Context

A repo without transcripts (finished, or built before the plugin) gets no course. The schema requires a session and allows only transcript, pr and inferred sources.

## Options considered

- **Change step 5 now**: Make `session_ids` optional, add a code source kind, and feed a file tree instead of a digest.
- **Phase 1, next to git backfill** (chosen): Keep step 5 transcript-only and plan code-only sources with the git-history backfill.

## Decision

Phase 1, next to git backfill

## Tradeoffs

Code-only repos wait; the step 4 models are not reopened before the transcript path has had one live run. Code-only notes carry no misconception and tempt invented rationale.

## Upgrade trigger

Phase 1, once the transcript path has had a live run.
