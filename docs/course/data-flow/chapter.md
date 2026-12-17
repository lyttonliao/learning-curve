# Data flow

Every feature in learning-curve is one leg of a single pipeline: raw material comes in (a session transcript, or the committed code), the model turns it into structured JSON, code checks that JSON against the source it cites, and only then is anything written to `docs/`. Knowing this path tells you where any new piece of code plugs in and which check guards it.

There are two entry paths, and they meet at the same writer:

- **Session path:** the `SessionEnd` hook copies the transcript and queues it; later, `/learning-curve` digests each queued session, stages notes and decisions, and writes them through `notes` and `adr`.
- **Code path:** `/code-lessons` reads the repo at one commit through `code tree` and `code files`, stages notes that cite code, and writes them through the same `notes` command; `code refs` checks the course openings.

Both paths share one rule: the model never writes to `docs/` directly. It writes a staged payload to `.course/staged/`, and a CLI validates and writes it.

## Where the checks run

Most checks run in one place: inside Pydantic, when a CLI loads the staged JSON. The CLI injects the outside facts a check needs (which transcript lines exist, how long a file is at a commit) as validation context. The rest run in the CLI after loading, or at the moment of writing.

| When | Check | Code |
|---|---|---|
| Hook | The session id is safe to use as a filename (blocks `../x`) | `76ae644:learning_curve/course.py:L107-108` |
| Load | The file reads and parses as JSON; every failure becomes one JSON error shape | `76ae644:learning_curve/cli.py:L38-47` |
| Load, schema | No unknown keys (`extra="forbid"`), types, `Literal` values, lengths | `76ae644:learning_curve/models.py:L10-13` |
| Load, citation | A ref's format fits its kind, and a line range is not reversed | `76ae644:learning_curve/models.py:L52-61` |
| Load, citation | A transcript ref lands on an entry in that session's digest (context: `markers`) | `76ae644:learning_curve/models.py:L63-78` |
| Load, citation | A code ref's file exists at its commit and the range fits inside it (context: `line_count`) | `76ae644:learning_curve/models.py:L80-96` |
| Load, cross-field | A note's transcript refs cite its own `session_ids`; a decision's `chosen` names an option | `76ae644:learning_curve/models.py:L187-197`, `76ae644:learning_curve/models.py:L112-117` |
| After load | `notes`: the session is listed on every note; `validate` and `adr`: a transcript ref needs `--session` | `76ae644:learning_curve/notes.py:L39-45`, `76ae644:learning_curve/validate.py:L25-27` |
| Pre-flight | Every note's target path: slug not taken, `updates` target exists and keeps its category, part, misconception and alternatives; no two notes write one file | `76ae644:learning_curve/notes.py:L47-60`, `76ae644:learning_curve/concept.py:L75-104` |
| Write | Create-or-fail: a new note or ADR never overwrites a file | `76ae644:learning_curve/concept.py:L116`, `76ae644:learning_curve/adr.py:L85` |
| Openings | `code refs` runs the same `Source` check on every ref in a Markdown file | `76ae644:learning_curve/code.py:L81-90` |

The context checks skip when no context is passed (`76ae644:learning_curve/models.py:L70-72`), so a CLI that forgets to pass one lets every citation through. That is why `notes` without `--session` passes an empty marker set rather than none: every transcript ref then fails instead of skipping.

## Decisions

**The boundary** ([ADR 0040](../../decisions/0040-check-citations-against-the-digest-through-pydantic-validati.md)). A cited line must exist in its source, but a Pydantic model sees only the note. Chosen: the CLI passes the outside facts as validation context, so a bad citation takes the same `ValidationError` path as any schema error. This is what lets the model propose and the code decide. [Data models](../data-models/chapter.md) covers how the check works.

### Rules for adding an input

The other decisions are about the input side: how raw material is captured and handed to the model. Together they are the checklist for any new input path. The code path was built by them:

| Rule | Decision | How the code path follows it |
|---|---|---|
| Capture at the event, process later in one batch | [ADR 0013](../../decisions/0013-queue-sessions-at-session-end-extract-later.md): the hook only copies and queues; a model call on every session end would be slow and costly | `/code-lessons` runs when the user starts it, not on every commit |
| Snapshot the input; never keep a pointer to something that can vanish | [ADR 0014](../../decisions/0014-copy-the-transcript-instead-of-storing-its-path.md): Claude Code deletes transcripts after 30 days by default, so `session_end` copies the file | A ref pins a SHA, not `HEAD` |
| Give the model a form with stable, citable positions | [ADR 0024](../../decisions/0024-extract-from-the-transcript-digest-not-a-summary.md): a summary has no line numbers and drops detail; the digest keys text by raw transcript line | `code files` prints `L<n>` as the line in the blob |
| Read all of it, no retrieval | [ADR 0031](../../decisions/0031-read-the-whole-digest-for-extraction-no-rag-or-embeddings.md): retrieval-augmented generation (RAG) needs a query, and the important concepts are not known in advance | The model reads every picked file whole |
| Join the existing writer through validation context, not a new flag | [ADR 0091](../../decisions/0091-make-session-optional-instead-of-adding-a-code-flag.md): a `--code` mode would be a second code path plus rules for combining it with `--session` | Without `--session`, `notes` passes an empty marker set plus `code_context` |

## Code it spans

1. [Session path](session-path.md): `hooks/hooks.json`, `learning_curve/course.py`, `learning_curve/transcript.py`, `learning_curve/cli.py`, `learning_curve/notes.py`, `learning_curve/adr.py`, `learning_curve/concept.py`.
2. [Code path](code-path.md): `learning_curve/code.py`, then the same `notes.py` and `concept.py`.
