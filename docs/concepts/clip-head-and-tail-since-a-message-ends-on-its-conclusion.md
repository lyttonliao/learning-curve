---
title: "Clip head and tail, since a message ends on its conclusion"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 4
rubric: {"usage": {"reason": "`transcript` clips entries: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "The extractor guesses a recommendation the clip removed and stages a wrong decision; caught at review only if the dev remembers the choice, then re-extracted.", "grade": 2}, "centrality": {"reason": "A detail of the digest's cap.", "grade": 1}, "level": {"reason": "Truncating head and tail keeps a message's conclusion; practical text-processing judgment.", "grade": 1}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c", "03bfbabe-f272-4cb9-9092-6cc7411f5dd5"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L394"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L397-422"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L12-69"}, {"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L163"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0029-cap-digest-entries-at-an-8-000-character-head-tail-guard.md:L13-18"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L14"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L27-35"}, {"kind": "code", "ref": "6c3f50b:tests/test_transcript.py:L46-49"}, {"kind": "commit", "ref": "8fc6c9c"}]
tags: ["digest", "truncation"]
---

# Clip head and tail, since a message ends on its conclusion

## Explanation

Head-only clipping assumes the decision comes first, but assistant messages usually explain, then recommend last. Example: a 2,500-character comparison ending "Recommendation: option B" loses its last 500 characters; the next entry says "go with your recommendation", and the extractor sees agreement to something not in the digest. A guard that keeps head and tail keeps the message's setup and its own conclusion, not context for the whole conversation.

## Why it came up

Step 4 mastery check on what the digest could lose, and a quiz on why `_clip` keeps the end.

## Misconception

Thought the head holds the decision and the tail extra details or context for the whole conversation; the tail holds that message's own conclusion.
