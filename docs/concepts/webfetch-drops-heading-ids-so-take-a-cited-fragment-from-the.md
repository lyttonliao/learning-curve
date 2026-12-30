---
title: "WebFetch drops heading ids, so take a cited fragment from the HTML"
kind: "concept"
category: "Planning and scope"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "Context only: research runs in the skill, through no entry point.", "grade": 0}, "gap_cost": {"reason": "Dev cites guessed fragments; every course source opens at the page top and some quotes are summaries, found when a reader follows a link, fixed by re-researching each source.", "grade": 2}, "centrality": {"reason": "A detail inside the section on citing outside sources.", "grade": 1}, "level": {"reason": "Tool gotcha: a fetch tool's Markdown loses anchors and summarizes; experience does not reliably teach it.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:skills/code-lessons/SKILL.md:L74-75"}, {"kind": "commit", "ref": "ea5d59e"}]
tags: ["claude-code", "citations", "research"]
---

# WebFetch drops heading ids, so take a cited fragment from the HTML

## Explanation

WebFetch returns a page as Markdown without the heading `id` attributes a `#fragment` needs, and summarizes the parts of a long page it does not return verbatim. A fragment guessed from heading text passes a URL format check but lands at the top of the page. So the section id comes from the raw HTML (`curl -s <url> | grep -o 'id="[^"]*"'`), and a claim is quoted or cited only after re-fetching the part that holds it.

## Why it came up

`code-lessons` step 7 cites each section opening's sources as a URL with a `#fragment`; a guessed fragment passes the format check but lands at the page top.
