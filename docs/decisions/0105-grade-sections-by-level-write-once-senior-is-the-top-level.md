---
number: 105
title: "Grade sections by level, write once; senior is the top level"
date: 2026-12-29
status: "accepted"
source: {kind: "commit", ref: "a13d7b0"}
---

# 0105. Grade sections by level, write once; senior is the top level

## Context

A topic has no level; its sections do. Regenerating the course per reader level is inefficient. The course needs one pool of sections, written once, that each reader's level filters.

## Options considered

- **regenerate per level**: Write the course again for each reader level.
- **tags on blocks**: Grade blocks inside a section; rejected because every subset must still read coherently.
- **section grade, level hides**: Grade whole sections and hide sections below the reader's level.
- **section grade, opt-in default** (chosen): Grade whole sections; level only sets which sections /select checks by default, and below-level sections stay available to opt in. Staff is removed, so senior is the top level.

## Decision

section grade, opt-in default

## Tradeoffs

One text serves every level, so its depth can't be tailored: a senior reads definitions they already know, and a beginner reads at a senior's pace. Section grades are one author's call in the outline, with no blind-grader agreement check like note levels had.
