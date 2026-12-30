---
title: "A blind grader gets numbered notes, never the answer key"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "Context only: no entry point reads evals/; grader runs happen by hand (0 of 17).", "grade": 0}, "gap_cost": {"reason": "Dev lets graders read `docs/concepts/`; they copy the stored grades, agreement reads near 100%, and the rubric is kept on false evidence until a truly blind run disagrees and notes are regraded.", "grade": 2}, "centrality": {"reason": "A detail inside the section on testing a grader honestly.", "grade": 1}, "level": {"reason": "Blinding a grader to the reference to avoid leakage into its agreement is evaluation methodology.", "grade": 2}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:evals/grader-runs/run5-spec.md:L3-5"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run6-spec.md:L3"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run5-key.json:L1-4"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L11"}]
tags: ["evals", "leakage"]
---

# A blind grader gets numbered notes, never the answer key

## Explanation

Graders in runs 5 and 6 read `blind.json`, where notes carry only numeric ids, and the spec forbids reading `docs/concepts/` and `evals/`, where the stored grades and the dev's orders live. The id-to-slug map sits in a key file the grader never opens (`run5-key.json`). A grader that can read the stored grade copies it, so agreement measures copying, not judgment. Run 6 also forbids the source code, since `level` is graded from the concept alone; run 5 allows it to count entry points for `usage`.

## Why it came up

The run 5 and run 6 specs restrict what a grader may read, and each run keeps its id-to-slug key in a separate file.
