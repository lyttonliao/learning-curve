---
number: 64
title: "Review the whole batch once, by category, after every session is extracted"
date: 2026-12-04
status: "accepted"
source: {kind: "transcript", ref: "4c397b59-1599-4c59-a9a0-25bdc88630ac:L391-401"}
---

# 0064. Review the whole batch once, by category, after every session is extracted

## Context

The first live run staged too many notes to confirm one by one per session.

## Options considered

- **One session at a time**: Extract, check, review, write and mark done each session before the next.
- **Batch review by category** (chosen): Extract and check every session in the batch, review once (decisions one by one, notes by category), then write session by session in queue order.

## Decision

Batch review by category

## Tradeoffs

A concept that recurs within the batch cannot use `updates` at extraction, since the earlier note is only staged; it gets the same title and category and becomes an update at write time, with its prose from the later session.
