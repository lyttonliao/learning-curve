# Data flow

Every feature in learning-curve is one leg of a single pipeline: raw material comes in (a session transcript, or the committed code), the model turns it into structured JSON, code checks that JSON against the source it cites, and only then is anything written to `docs/`. Knowing this path tells you where any new piece of code plugs in and which check guards it.

There are two entry paths, and they meet at the same writer:

- **Session path:** the `SessionEnd` hook copies the transcript and queues it; later, `/learning-curve` digests each queued session, stages notes and decisions, and writes them through `notes` and `adr`.
- **Code path:** `/code-lessons` reads the repo at one commit through `code tree` and `code files`, stages notes that cite code, and writes them through the same `notes` command; `code refs` checks the course openings.

Both paths share one rule: the model never writes to `docs/` directly. It writes a staged payload to `.course/staged/`, and a CLI validates and writes it.

## Decisions

- **Queue at session end, extract later** ([ADR 0013](../../decisions/0013-queue-sessions-at-session-end-extract-later.md)). Decisions made in chat vanish when old transcripts are deleted, so something must capture each session. Extracting inside the hook would run a model call on every session end. Chosen: the hook only copies and queues; extraction runs later in one pass the user starts.
- **Copy the transcript, not its path** ([ADR 0014](../../decisions/0014-copy-the-transcript-instead-of-storing-its-path.md)). Because extraction is deferred and Claude Code deletes transcripts after 30 days by default, a stored path can point at nothing by the time it is read. Chosen: `session_end` copies the file into `.course/transcripts/`.
- **Extract from the digest, not a summary** ([ADR 0024](../../decisions/0024-extract-from-the-transcript-digest-not-a-summary.md)). A summary is shorter input, but it has no line numbers to cite and drops the detail a lesson needs. Chosen: the digest, conversation text keyed by the transcript's own line numbers.
- **Read the whole digest, no retrieval** ([ADR 0031](../../decisions/0031-read-the-whole-digest-for-extraction-no-rag-or-embeddings.md)). Retrieval-augmented generation (RAG) finds chunks near a query, but the important concepts are not known in advance, so there is nothing to query for. Chosen: read every chunk, emit notes, merge.
- **Extract lessons from code** ([ADR 0072](../../decisions/0072-phase-1-starts-with-lessons-extracted-from-code.md)). With heavy delegation, the gaps sit in AI-written code nobody discussed, which no transcript holds. Chosen: build the code path first in Phase 1.
- **Optional `--session`, not a `--code` flag** ([ADR 0091](../../decisions/0091-make-session-optional-instead-of-adding-a-code-flag.md)). A code-only note has no session. A `--code` mode would be a second code path plus a rule for combining it with `--session`. Chosen: without `--session`, `notes` passes an empty marker set, so code refs load and any transcript ref is rejected. That is why both paths can end at one writer.

## Code it spans

1. [Session path](session-path.md): `hooks/hooks.json`, `learning_curve/course.py`, `learning_curve/transcript.py`, `learning_curve/cli.py`, `learning_curve/notes.py`, `learning_curve/adr.py`, `learning_curve/concept.py`.
2. [Code path](code-path.md): `learning_curve/code.py`, then the same `notes.py` and `concept.py`.
