---
title: "Normalize a slug again after truncating it"
kind: "concept"
category: "Writing files safely"
part: "project"
importance: 2
rubric: {"usage": {"reason": "`adr` and `notes` build filenames from titles: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev skips the second strip; a long title yields a filename ending in a hyphen, noticed in the file list and fixed in one line.", "grade": 1}, "centrality": {"reason": "A string edge case AI gets right or a glance catches.", "grade": 0}, "level": {"reason": "Re-normalize after truncation since a cut can expose a separator; edge-case care.", "grade": 1}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L509"}, {"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L519"}, {"kind": "code", "ref": "6c3f50b:learning_curve/text.py:L6-14"}, {"kind": "code", "ref": "6c3f50b:tests/test_text.py:L6-19"}]
tags: ["adr", "files"]
---

# Normalize a slug again after truncating it

## Explanation

`slugify` lowercases, replaces each run of non-`[a-z0-9]` characters with one hyphen (the `+` stops `uv!! ` becoming `uv---`), strips hyphens, cuts to 60 characters, then strips again: the cut can end on a hyphen, as with 59 `a` plus ` b`. An empty result, as for `!!!` or `日本語`, falls back to `untitled` so the filename is never `0001-.md`. The `[a-z0-9]` class is ASCII only on purpose: filenames and URLs stay portable with no transliteration library, at the cost of non-English titles losing their slug.

## Why it came up

Piece 2 of the ADR writer.
