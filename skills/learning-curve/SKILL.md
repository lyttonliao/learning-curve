---
name: learning-curve
description: Review queued Claude Code sessions and turn them into ADRs and concept notes for the course. Use when the user asks to review sessions, update the course, or extract decisions or concepts.
disable-model-invocation: true
allowed-tools: Bash(uv run *)
---

# Learning curve review

Turn each queued session into candidate decisions (ADRs) and concept notes, have the user confirm each one, then write them.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## What this app is for

learning-curve turns a project's development history into a course, so a developer who builds fast with AI still retains the concepts, tradeoffs and fundamentals behind the code. Quizzes and chapters are generated later from two records you produce here:

- **Decisions (ADRs):** a choice between alternatives, with the rejected options and why.
- **Concept notes:** what the developer needed to understand along the way: a `concept`, a `tradeoff`, or a `debug` lesson. Each note must hold enough to write one quiz question from.

The course teaches *how the code got here*, not a snapshot of it. A note is worth writing when not knowing it would stop the developer from explaining, changing, debugging or reviewing this code.

## 1. Init

If `.course/` does not exist, run `course init`, then tell the user that from now on each session's transcript is copied and queued when the session ends. Stop: there is nothing queued yet.

## 2. Gather context

1. Run `course queue`. It prints one session id per line. If it prints nothing, tell the user the queue is empty and stop.
2. List existing ADR titles (`docs/decisions/*.md`) and concept note slugs (`docs/concepts/*.md`, the filename without `.md`). You need them to avoid duplicates.
3. Take the queued sessions one at a time, oldest first, and finish steps 3–6 for a session before starting the next. Re-list ADR titles and note slugs before each session, so a concept written from an earlier session becomes an `updates: <slug>`, not a duplicate.
4. For the current session, run `transcript .course/transcripts/<session_id>.jsonl` to print its digest.

Never read a raw transcript (`*.jsonl`). Work only from the digest: it is the only text whose line markers are valid citations.

## 3. Extract candidates

Read one session's digest and extract both kinds of candidate. Zero candidates of either kind is a valid result. Never invent options, rationale or mistakes that the digest does not show.

### Citations

Each digest entry starts with a marker naming its transcript line, such as `L64 assistant: `. Cite a source as `<session_id>:L<n>` or `<session_id>:L<n>-<m>`, where both `n` and `m` are entry markers in this digest. Never cite a line number you counted inside an entry: the CLI rejects it.

### Decisions

A decision needs, visible in the digest, at least two alternatives weighed (or a disagreement between the user and the assistant) and a choice. If either is missing, it is not a decision.

- Skip a decision whose title matches an existing ADR.
- If it reverses an existing ADR, say so when you show it, and offer to mark the old ADR `superseded-by-NNNN` once the new one is written.
- Use `status: provisional` with an `upgrade_trigger` when the choice was explicitly temporary ("for now", "until"); otherwise `accepted`.

Print the schema with `validate --schema`.

### Concept notes

Payload fields: `title`, `kind`, `explanation` (max 600 chars), `why_it_came_up`, `category` (a plain-language topic; reuse an existing note's category when it fits), `rubric`, `session_ids` (must include this session), `sources`, and optionally `alternatives`, `misconception`, `tags`, `updates`.

- **Merge rule:** merge two notes only when one quiz question would test both. Example: a `fullmatch` note merges into the regex dispatch note it serves; three notes about different validators stay apart.
- **Recurrence:** if a concept matches an existing note slug, set `updates: <slug>` instead of writing a new note. The writer merges `session_ids` and `sources`. Keep the note's `category`: the CLI rejects an update that changes it.
- **Misconception:** set it only when the *developer* got something wrong and was corrected. The assistant correcting itself is not a misconception, and "incomplete" is not "wrong".

**Rubric.** Answer three yes/no questions per note. Write each `reason` (one line) before its `yes`. Answer all three even when an earlier one is yes.

| Key | Question | Example from this project |
|---|---|---|
| `core` | Is it what the app does, or why it is built this way? | Validate LLM output at a trust boundary and return errors as JSON, so the model can retry. |
| `mechanism` | Does the app's code depend on how this works? | Pydantic cross-field model validators: `Decision` relies on them to check `chosen` names an option. |
| `pitfall` | Would not knowing it let a bug or bad pattern through review? | A field named `date` shadows the `date` type inside the model. |
| (none) | All three no | `requires-python` in `pyproject.toml`. |

Code computes importance from these answers; never state a level yourself.

## 4. Check before showing

Write each session's payloads to `.course/staged/`:

- Each decision: `.course/staged/<session_id>-decision-<k>.json`, then run `validate --session <session_id> <file>`.
- All concepts as one JSON list: `.course/staged/<session_id>-concepts.json`, then run `notes --check --session <session_id> <file>`.

On errors, fix the payload from the digest and rerun. If a candidate cannot pass without inventing something, drop it and tell the user why.

## 5. Review with the user

Show every candidate that passed, numbered, grouped by session: decisions first, then concepts. For each, show title, kind, the explanation or chosen option, its citations, and any flags (reverses an ADR, updates an existing note).

The user confirms, edits or rejects each one. Apply edits to the staged payload and rerun the check. Write nothing until the user has decided on every candidate in that session.

## 6. Write

1. For each confirmed decision: `adr --session <session_id> <file>`. Print the path.
2. Remove rejected concepts from the list, then run `notes --session <session_id> <file>` once. It writes all notes or none.
3. If a write fails, show the error and stop; do not mark the session done.
4. When a session's writes succeed (or the user rejected everything in it), run `course done <session_id>`.
5. If a new ADR reverses an old one and the user agreed, set the old ADR's `status` to `superseded-by-NNNN`.

End with a summary: per session, the ADRs and notes written and the count rejected.
