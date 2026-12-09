---
title: "A golden set turns hand labels into a score for the extractor"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "Evals run outside the 9 entry points.", "grade": 0}, "gap_cost": {"reason": "Dev ships the rubric without a reference; grades drift unseen, and every stored grade must be re-extracted once noticed.", "grade": 2}, "centrality": {"reason": "A chapter on evaluating LLM output is built on it.", "grade": 3}, "level": {"reason": "Building a golden set to score an automated grader against hand labels is evaluation practice beyond feature work.", "grade": 2}}
session_ids: ["03bfbabe-f272-4cb9-9092-6cc7411f5dd5", "9b32ddf7-040f-498f-b40c-713ee06a51dd"]
sources: [{"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L220"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L251"}, {"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L57-83"}]
tags: ["evals", "llm"]
---

# A golden set turns hand labels into a score for the extractor

## Explanation

Hand-rate a set of notes once, then run the extractor on the same session and measure how often its grades agree with yours. The 16 spike notes with the dev's confirmed levels became that reference. Agreement says whether a cheaper setup (one call) is good enough or a separate grading call earns its cost; grading the same session twice also measures drift. Review verdicts are free labels too: rejecting 5 of 17 notes gives a precision number.

## Why it came up

Choosing how to make the LLM's importance judgment accurate; earlier, the dev proposing to store review verdicts.
