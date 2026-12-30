---
title: "Too many fine-grained notes force the rubric to rank minutiae"
kind: "tradeoff"
category: "Pipeline design"
part: "project"
importance: 6
rubric: {"usage": {"reason": "The extraction bar shapes every note `notes` writes: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Extractor writes a note per fact; quizzes bury the dev in trivia, and every session is re-extracted once the bar changes.", "grade": 2}, "centrality": {"reason": "Opens the section on what is worth extracting.", "grade": 2}, "level": {"reason": "Granularity of extracted items: too many fine notes cannot be fixed by ranking; content/system design.", "grade": 2}}
session_ids: ["0533bd23-2473-4388-a5bd-83fa056cc10c"]
sources: [{"kind": "transcript", "ref": "0533bd23-2473-4388-a5bd-83fa056cc10c:L429-465"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L14"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L216"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0094-teach-high-level-concepts-as-the-course-core-with-mechanics.md:L13"}, {"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L10"}]
tags: ["extraction", "scope"]
---

# Too many fine-grained notes force the rubric to rank minutiae

## Explanation

The hold-out extraction wrote 21 notes from one session, and the dev rated 17 of them the lowest level. Ranking cannot fix that: if most notes are trivia, most should not exist. Focusing on minutiae overloads the learner. The proposed bar: would a senior engineer bring it up walking a new teammate through this code in 10 minutes? On `601fbf50` it keeps about 4 of 21, such as cross-field validators and errors as JSON for retry.

## Why it came up

The dev's blind ratings scored 30% against the rubric, and the dev pushed back on notes about every small piece of code.
