---
title: "Agreement on matched notes does not measure recall"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "Context only: the check runs by hand outside the 17 entry points.", "grade": 0}, "gap_cost": {"reason": "Dev trusts high agreement from an extractor that skips hard notes; the course silently lacks them until someone counts recall and re-extracts.", "grade": 2}, "centrality": {"reason": "A detail of reading a golden-set score.", "grade": 1}, "level": {"reason": "Scoring only matched items hides recall; denominator bias in evaluation is methodology.", "grade": 2}}
session_ids: ["0533bd23-2473-4388-a5bd-83fa056cc10c"]
sources: [{"kind": "transcript", "ref": "0533bd23-2473-4388-a5bd-83fa056cc10c:L99"}, {"kind": "transcript", "ref": "0533bd23-2473-4388-a5bd-83fa056cc10c:L184"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0069-the-blind-hold-out-rates-extracted-titles-not-a-raw-session.md:L26"}, {"kind": "code", "ref": "6c3f50b:evals/golden-set.json:L3"}, {"kind": "code", "ref": "6c3f50b:evals/golden-set.json:L6-12"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L11"}, {"kind": "commit", "ref": "0cc22f7"}]
tags: ["evals", "recall"]
---

# Agreement on matched notes does not measure recall

## Explanation

Each run is scored against the golden set on its own, comparing levels only on notes the run found. A golden note the extractor skipped drops out of the denominator, so an extractor that skips the hard notes can score higher by finding fewer. Run 1 skipped `requires-python` and `.gitignore`, so neither counted. Agreement measures accuracy on matches; recall, how many golden notes were found, needs its own count.

## Why it came up

A quiz on whether a note found in only one run counts toward drift or agreement.

## Misconception

Thought a note found in only one run counts toward neither metric; it counts toward agreement for the run that found it.
