---
title: "Re-find a cited block by its content, not by shifting its line numbers"
kind: "debug"
category: "Pipeline design"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Context only: re-locating refs is the drift skill's judgment, not code in an entry point.", "grade": 0}, "gap_cost": {"reason": "Dev shifts old line numbers; re-cited notes point at the neighbouring test yet pass `notes --check`, caught only if review shows the cited line, then re-cited by hand.", "grade": 2}, "centrality": {"reason": "Opens the section on keeping code citations current.", "grade": 2}, "level": {"reason": "Line numbers are unstable anchors and content is the stable one, as patch context shows; learned shipping features.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:skills/drift/SKILL.md:L30"}, {"kind": "code", "ref": "6c3f50b:skills/drift/SKILL.md:L54"}, {"kind": "commit", "ref": "199cb61"}]
tags: ["citations", "drift"]
---

# Re-find a cited block by its content, not by shifting its line numbers

## Explanation

After a file changes, a line ref's new position is not the old one plus an offset read from the diff: an edit above the block moves it by an amount one hunk cannot show. The drift skill re-reads the file at `HEAD` and finds each cited block by its content (the function, class or test name and its body), then shows each new ref with the first line it cites, so a ref that lands on a neighbour shows in review even though it passes the ref check.

## Why it came up

A headless drift run re-cited a moved test by shifting line numbers and landed on its neighbour; the ref still passed the check.
