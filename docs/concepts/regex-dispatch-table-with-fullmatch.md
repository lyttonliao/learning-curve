---
title: "Regex dispatch table with `fullmatch`"
kind: "concept"
category: "Validating LLM output"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`Source` refs are checked in `validate`, `adr` and `notes`: 3 of 9.", "grade": 2}, "gap_cost": {"reason": "Dev uses `match`; a ref with trailing text is saved as a valid citation, found when someone follows it, fixed by hand.", "grade": 2}, "centrality": {"reason": "match vs fullmatch anchoring; a validation detail", "grade": 1}, "level": {"reason": "fullmatch vs match anchoring for validation is a mid-level regex point.", "grade": 1}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e", "c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L239"}, {"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L298"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L109-114"}]
tags: ["regex"]
---

# Regex dispatch table with `fullmatch`

## Explanation

`re.match` anchors only at the start, so `abc:L12-20 see above` or `#12 and #13` pass with trailing junk. `re.fullmatch` requires the pattern to cover the whole string, so garbage refs cannot be saved into ADR frontmatter as citations.

## Why it came up

Quiz on why `check_ref_matches_kind` uses `fullmatch`.

## Misconception

Thought `fullmatch` rejects special characters like `:` and `-`; they are part of valid refs, and the difference is trailing text after a valid prefix.
