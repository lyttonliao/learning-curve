---
title: "Split pages at record boundaries; an oversized record gets its own page"
kind: "concept"
category: "Pipeline design"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`code history`, plus `pytest`: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Pages cut at a character count split a commit body; the harvest reads half a reason and states a rationale the cut text qualified, caught in review or not at all.", "grade": 2}, "centrality": {"reason": "A detail inside sizing model input.", "grade": 1}, "level": {"reason": "Pagination on record boundaries with a total count is learned shipping APIs.", "grade": 1}}
session_ids: []
sources: [{"kind": "commit", "ref": "37c6ef4"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L119-149"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L236-249"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0103-holistic-harvest-fans-out-one-subagent-per-area-history-page.md:L13-23"}]
tags: ["context-window", "pagination"]
---

# Split pages at record boundaries; an oversized record gets its own page

## Explanation

`history` fills a page with whole commits until the next would pass `_MAX_CHARS`, then starts a new page; a commit bigger than the cap gets a page to itself, so nothing is cut or dropped. The header `page 2 of 3` tells the caller how many pages to request with `--page`, and a page past the last is an error naming the count. Rejecting output past the cap, the earlier behaviour, failed for one file whose own history passes it.

## Why it came up

The harvest reads every commit message for an area; ADR 0103 weighs paging against filtering and rejecting past the cap.
