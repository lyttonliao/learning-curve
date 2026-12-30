---
number: 106
title: "Drift updates replace code refs; harvest updates keep refs into other files"
date: 2026-12-29
status: "accepted"
source: {kind: "transcript", ref: "bdbe8e31-3244-44e2-944e-8d5f9f58c786:L1606"}
---

# 0106. Drift updates replace code refs; harvest updates keep refs into other files

## Context

ADR 0100 made an update that brings code refs drop all of the note's old ones, written for drift review, which re-cites a note's whole code evidence at HEAD. Harvest updates add one session's evidence: a note citing `a.py` and `b.py` that recurs in a session about `a.py` lost its only ref into `b.py`. Narrowing the rule to files the update re-cites (eb30a88) broke drift instead: after a rename from `a.py` to `c.py`, the old `a.py` ref stays and `code drift` lists the note forever, and a file the lesson no longer needs can never be dropped.

## Options considered

- **Per-update flag** (chosen): `replace_code: true` drops every old code ref; without it, only old refs into files the update re-cites are dropped. Drift sets it, harvest does not.
- **Replace all code refs** (ADR 0100): drift works; a harvest update loses refs into files its session did not touch.
- **Narrow rule plus rename-following**: ask git which old paths were renamed to a re-cited one. Fixes renames, but still cannot drop a file the lesson no longer needs, and puts git in `plan_concept`.

## Decision

Per-update flag

## Tradeoffs

A drift payload that forgets the flag keeps stale refs; a harvest payload that sets it loses evidence. The model field is one more thing the skills must get right.
