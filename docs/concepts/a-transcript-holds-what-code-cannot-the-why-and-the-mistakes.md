---
title: "A transcript holds what code cannot: the why and the mistakes"
kind: "tradeoff"
category: "Pipeline design"
part: "project"
importance: 9
rubric: {"usage": {"reason": "`transcript` builds the digest that carries the why: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev adds code-only extraction unmarked; notes state invented rationales as fact and quizzes test them, unnoticed until someone checks a note against history.", "grade": 3}, "centrality": {"reason": "Opens the section on what the extraction input can hold.", "grade": 2}, "level": {"reason": "Code shows what, not why; rationale lives in discussion and commit messages.", "grade": 1}}
session_ids: ["9b32ddf7-040f-498f-b40c-713ee06a51dd"]
sources: [{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L96-111"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0024-extract-from-the-transcript-digest-not-a-summary.md:L26"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L221"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0053-keep-extraction-transcript-only-code-only-courses-go-to-phas.md:L27"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0090-pin-a-code-ref-to-a-commit.md:L13"}, {"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L12"}, {"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L50-51"}]
tags: ["provenance", "extraction"]
---

# A transcript holds what code cannot: the why and the mistakes

## Explanation

Code shows what the pre-flight in `notes.py` does. Why it beat the alternatives shows only if a commit message says so, and the developer's mistake (the swapped `except`) never shows in code. So a code-only note has no `misconception`, the `corrected` and `recurred` signals never fire, and the extractor is tempted to invent a rationale. Notes built from code alone cite the code and commits, state only reasons those show, and are reviewed before they are written.

## Why it came up

The dev wanted courses for repos without transcripts.
