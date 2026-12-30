---
title: "A heading inside a code fence is not a heading"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`_section` runs in `notes` updates and pytest: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "With a whole-note search, updating a note that quotes the heading in a code block refuses or copies the wrong text as its misconception; found when that update runs, fixed in `_section`.", "grade": 1}, "centrality": {"reason": "A detail of reading rendered notes back.", "grade": 1}, "level": {"reason": "Respecting a format's quoting context when scanning text is learned on the job.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L66-82"}, {"kind": "code", "ref": "6c3f50b:tests/test_concept.py:L109-113"}, {"kind": "commit", "ref": "8989c9d"}]
tags: ["markdown", "parsing"]
---

# A heading inside a code fence is not a heading

## Explanation

Markdown treats lines between ``` fences as literal text, so `## Misconception` inside a code block is content, not a section. A search over the whole note finds it anyway. `_section` walks the lines, flips a `fenced` flag on each ``` line, and counts a `## ` line as a heading only outside a fence. A note whose explanation shows the heading in a code block then has no Misconception section, as rendered.

## Why it came up

The update writer reads the old note's `## Misconception` to carry it over; the commit says a whole-note search made a note that showed that heading in a code block refuse a valid update.
