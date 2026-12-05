---
name: learning-curve
description: Review queued Claude Code sessions and turn them into ADRs and concept notes for the course. Use when the user asks to review sessions, update the course, or extract decisions or concepts.
disable-model-invocation: true
allowed-tools: Bash(uv run *)
---

# Learning curve review

Turn every queued session into candidate decisions (ADRs) and concept notes, review them with the user in one pass (decisions one by one, notes by category), then write them.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## What this app is for

learning-curve turns a project's development history into a course, so a developer who builds fast with AI still retains the concepts, tradeoffs and fundamentals behind the code. Quizzes and chapters are generated later from two records you produce here:

- **Decisions (ADRs):** a choice between alternatives, with the rejected options and why.
- **Concept notes:** what the developer needed to understand along the way: a `concept`, a `tradeoff`, or a `debug` lesson. Each note must hold enough to write one quiz question from.

The project is the textbook, not the subject. Extract the most valuable lessons the code teaches: the fundamentals it rests on, how the libraries and tools it uses behave, and this project's own design choices. A note is worth writing when a gap in it would stop the developer from building on it later, or from changing, debugging or reviewing this code.

## 1. Init

If `.course/` does not exist, run `course init`, then tell the user that from now on each session's transcript is copied and queued when the session ends. Stop: there is nothing queued yet.

## 2. Gather context

1. Run `course queue`. It prints one session id per line, oldest first. If it prints nothing, tell the user the queue is empty and stop. Process sessions in exactly this order; never reorder them yourself. Take at most the first 5 per run, so the batch fits one context, and tell the user how many remain for the next run.
2. List existing ADR titles (`docs/decisions/*.md`), concept note slugs (`docs/concepts/*.md`, the filename without `.md`) and the `category:` line of each note. You need them to avoid duplicates and to reuse categories.
3. For each session, run `transcript .course/transcripts/<session_id>.jsonl` to print its digest.

Never open, `grep`, `head` or otherwise read a raw transcript (`*.jsonl`), and never use one to sort or inspect sessions. Work only from the digest: it is the only text whose line markers are valid citations.

## 3. Extract candidates

Take the sessions one at a time, in queue order, and run steps 3 and 4 for each before moving to the next. Read one session's digest and extract both kinds of candidate. Zero candidates of either kind is a valid result. Never invent options, rationale or mistakes that the digest does not show.

### Citations

Each digest entry starts with a marker naming its transcript line, such as `L64 assistant: `. Cite a source as `<session_id>:L<n>` or `<session_id>:L<n>-<m>`, where both `n` and `m` are entry markers in this digest. A range has one `L`: `<session_id>:L135-139`, never `L135-L139`. Never cite a line number you counted inside an entry: the CLI rejects it.

### Decisions

A decision needs, visible in the digest, at least two alternatives weighed (or a disagreement between the user and the assistant) and a choice. If either is missing, it is not a decision.

- Skip a decision whose title matches an existing ADR.
- If it reverses an existing ADR, say so when you show it, and offer to mark the old ADR `superseded-by-NNNN` once the new one is written.
- Use `status: provisional` with an `upgrade_trigger` when the choice was explicitly temporary ("for now", "until"); otherwise `accepted`.

Print the schema with `validate --schema`.

### Concept notes

Payload fields: `title`, `kind`, `explanation` (max 600 chars), `why_it_came_up`, `category` (one plain-language topic, such as "Validating LLM output"; reuse an existing category, or one you already used in this batch, when it fits), `part`, `rubric`, `session_ids` (must include this session), `sources`, and optionally `alternatives`, `misconception`, `tags`, `updates`.

- **Merge rule:** merge two notes only when one quiz question would test both. Example: a `fullmatch` note merges into the regex dispatch note it serves; three notes about different validators stay apart.
- **Part:** pick the one `part` the lesson transfers to. Ask: would it still matter in another project?
  - `fundamentals`: a frontend, backend or language concept that carries to other projects. Example: validating input at a trust boundary.
  - `tools`: how a library, API or platform the code uses behaves. Example: Pydantic runs `mode="after"` validators only once field validation passes.
  - `project`: this project's own design choice and its tradeoff. Example: why chapters are a derived join and not a field on the note.
  When a note mixes two, pick the part its quiz question would test.
- **One category per note.** A note is one concept, so it has one home. Put cross-cutting labels in `tags`.
- **Recurrence:** if a concept matches an existing note slug, set `updates: <slug>` instead of writing a new note. The writer merges `session_ids` and `sources`. Keep the note's `category` and `part`: the CLI rejects an update that changes either.
- **Recurrence within this batch:** if a concept matches one you staged from an earlier session in this batch, give it the same `title`, `category` and `part` and no `updates` (the note does not exist yet). Step 6 turns it into an update when it writes.
- **Misconception:** set it only when the *developer* got something wrong and was corrected. The assistant correcting itself is not a misconception, and "incomplete" is not "wrong".

**Rubric.** Answer three yes/no questions per note. Write each `reason` (one line) before its `yes`. Answer all three even when an earlier one is yes. Each `yes` must follow from its `reason`: a reason that argues no, followed by `yes: true`, is a contradiction. Reread each pair before you stage it.

Keep the three questions apart. Most notes answer no to `foundational`.

- `foundational` is yes only when the note is a fundamental that later concepts build on and that would carry to a different kind of project (trust boundaries, transactions, HTTP caching, the event loop). A library's API is not foundational: the cross-field validator below is Pydantic behaviour, so it is `mechanism`. This project's own design choices are not foundational either, however central they are to the app.
- `mechanism` is yes only when the app's code relies on how a library or the language behaves (Pydantic, the regex engine). A design choice in this project's own code is not a mechanism: how rules are split across validators, how one field refers to another, which directions a check covers. Answer those under `pitfall`. Project setup and dev tooling (lockfiles, the type checker, test fixtures) is not a mechanism either.
- `pitfall` is a review lesson: a pattern or mistake a reviewer must recognise to stop a bug.

| Key | Question | Example from this project |
|---|---|---|
| `foundational` | Is it a fundamental that other concepts build on and that carries to other projects? | Validate untrusted input at a trust boundary: here, LLM output is checked before it is written. |
| `mechanism` | Does the app's code depend on how this works? | Pydantic cross-field model validators: `Decision` relies on them to check `chosen` names an option. |
| `pitfall` | Would not knowing it let a bug or bad pattern through review? | A field named `date` shadows the `date` type inside the model. |
| (none) | All three no | `requires-python` in `pyproject.toml`. |

Code computes importance from these answers; never state a level yourself.

## 4. Check before review

Write each session's payloads to `.course/staged/`:

- Each decision: `.course/staged/<session_id>-decision-<k>.json`, then run `validate --session <session_id> <file>`.
- All concepts as one JSON list: `.course/staged/<session_id>-concepts.json`, then run `notes --check --session <session_id> <file>`.

On errors, fix the payload from the digest and rerun. If a candidate cannot pass without inventing something, drop it and tell the user why.

## 5. Review with the user

Review once, after every queued session is extracted and checked. Show nothing about citations or rubric answers unless the user asks.

1. **Decisions, one by one**, numbered: title, chosen option, rejected options, and any flag (reverses an ADR). The user confirms, edits or rejects each. Apply edits to the staged payload and rerun `validate`.
2. **Concept notes, by category.** Show one row per category: name, note count, how many sessions it came from, whether it is new or already has notes, and two or three example note titles. The user can:
   - **rename** a category: set the new name on every staged concept in it;
   - **merge** categories: set one name on every staged concept in both;
   - **drop** a category: remove its concepts from the staged lists;
   - ask to see a category's notes, and edit or drop single notes.
   A category that already has notes on disk cannot be renamed or merged away here: its updates must keep it (the CLI rejects a change). Tell the user, and offer to leave it as is.
3. Rerun `notes --check` on every changed list, and repeat until the user is done. Write nothing before that.

## 6. Write

For each session, in queue order:

1. For each confirmed decision: `adr --session <session_id> <file>`. Print the path.
2. Run `notes --check --session <session_id> <file>`. For each `already exists` conflict on a note written earlier in this run, set that concept's `updates` to the note's slug and rerun. The update must keep that note's misconception and alternatives.
3. Run `notes --session <session_id> <file>` once. It writes all notes or none. An empty list writes nothing; skip the call.
4. If a write fails, show the error and stop; do not mark that session or any later one done.
5. When the session's writes succeed, run `course done <session_id>`.
6. If a new ADR reverses an old one and the user agreed, set the old ADR's `status` to `superseded-by-NNNN`.

End with a summary: per session, the ADRs and notes written; per category, the note count; and the categories and decisions the user dropped.
