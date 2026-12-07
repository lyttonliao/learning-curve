---
number: 1
title: "Require Python 3.12, not 3.14"
date: 2026-11-18
status: "accepted"
source: {kind: "transcript", ref: "986bed3c-0c09-43de-bb13-a65782b0cb7e:L243-247"}
---

# 0001. Require Python 3.12, not 3.14

## Context

`requires-python` was `>=3.14`; every plugin user needs that Python, though uv can download it.

## Options considered

- **>=3.12** (chosen): Supported until October 2028, common on user machines; covers every feature used so far (`Self` is 3.11).
- **>=3.14**: Newest; forces most users to download a Python through uv.

## Decision

>=3.12

## Tradeoffs

Wider reach and smaller or no downloads, at the cost of features newer than 3.12, none of which the code needs.
