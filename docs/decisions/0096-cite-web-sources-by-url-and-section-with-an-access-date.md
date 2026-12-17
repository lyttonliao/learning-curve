---
number: 96
title: "Cite web sources by URL and section, with an access date"
date: 2026-12-17
status: "provisional"
source: {kind: "commit", ref: "04100c1"}
upgrade_trigger: "A review finds a cited section that does not support its claim."
---

# 0096. Cite web sources by URL and section, with an access date

## Context

General lessons cite docs and educational sources, which have no stable line numbers and change after they are cited.

## Options considered

- **Line-level refs**: Like code refs; web pages have no stable lines.
- **Fetch and check at validation time**: A page that changes or goes offline breaks old notes.
- **URL, section and access date** (chosen): Check the format only.

## Decision

URL, section and access date

## Tradeoffs

Nothing proves the cited section supports the claim; the access date only shows when it did.

## Upgrade trigger

A review finds a cited section that does not support its claim.
