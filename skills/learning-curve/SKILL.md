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

## Asking the user

Every choice in this skill goes to the user through `AskUserQuestion`, never as a question at the end of a reply: do the reasoning first, so the user only picks. Put the recommended option first, with `(Recommended)` in its label. Each question must read on its own, since the dialog can hide the reply above it: name the chapter, area, note or decision it is about. Limits: at most 4 questions a call and 2 to 4 options a question; the dialog adds `Other` for free text, so never add an option for it. An answer only the user can author (an ADR's fields) is asked in a reply instead. End the skill with one line naming the next command to type, such as `/learning-curve:select`, and why.

## What this app is for

learning-curve turns a project's development history into a course, so a developer who builds fast with AI still retains the concepts, tradeoffs and fundamentals behind the code. Quizzes and chapters are generated later from two records you produce here:

- **Decisions (ADRs):** a choice between alternatives, with the rejected options and why.
- **Concept notes:** what the developer needed to understand along the way: a `concept`, a `tradeoff`, or a `debug` lesson. Each note must hold enough to write one quiz question from.

The project is the textbook, not the subject. Extract the most valuable lessons the code teaches: the fundamentals it rests on, how the libraries and tools it uses behave, and this project's own design choices. A note is worth writing when a gap in it would stop the developer from building on it later, or from changing, debugging or reviewing this code.

## 1. Init

If `.lc-course/` does not exist, ask the user's level: **beginner**, **mid** or **senior**, by which level of concepts they already know. Run `course init --level <level>`, then tell the user that from now on each session's transcript is copied and queued when the session ends. Stop: there is nothing queued yet. The next command is `/learning-curve:code-lessons`, which builds the course from the code now.

## 2. Gather context

1. Run `course queue`. It prints one session id per line, oldest first. If it prints nothing, say the queue is empty, name the next command by what exists, and stop: no `.lc-course/docs/course/sections.txt`, `/learning-curve:code-lessons`; a course but no `.lc-course/selection.json`, `/learning-curve:select`; otherwise `/learning-curve:site` to read it or `/learning-curve:quiz`. Process sessions in exactly this order; never reorder them yourself. Take at most the first 5 per run, so the batch fits one context, and tell the user how many remain for the next run.
2. List existing ADR titles (`.lc-course/docs/decisions/*.md`), concept note slugs (`.lc-course/docs/concepts/*.md`, the filename without `.md`) and the `category:` line of each note. You need them to avoid duplicates and to reuse categories.
3. For each session, run `transcript .lc-course/transcripts/<session_id>.jsonl` to print its digest.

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

Payload fields: `title`, `kind`, `explanation` (max 600 chars), `why_it_came_up`, `category` (one plain-language topic, such as "Validating LLM output"; reuse an existing category, or one you already used in this batch, when it fits), `part`, `rubric`, `session_ids` (must include this session), `sources`, and optionally `misconception`, `tags`, `updates`.

- **Merge rule:** merge two notes only when one quiz question would test both. Example: a `fullmatch` note merges into the regex dispatch note it serves; three notes about different validators stay apart.
- **Part:** pick the one `part` the lesson transfers to. Ask: would it still matter in another project?
  - `fundamentals`: a frontend, backend or language concept that carries to other projects. Example: validating input at a trust boundary.
  - `tools`: how a library, API or platform the code uses behaves. Example: Pydantic runs `mode="after"` validators only once field validation passes.
  - `project`: this project's own design choice and its tradeoff. Example: why chapters are a derived join and not a field on the note.
  When a note mixes two, pick the part its quiz question would test.
- **One category per note.** A note is one concept, so it has one home. Put cross-cutting labels in `tags`.
- **Recurrence:** if a concept matches an existing note slug, set `updates: <slug>` instead of writing a new note. The writer merges `session_ids` and `sources`, except that an update's code refs replace the note's old refs into the same files; refs into other files stay. Leave `replace_code` unset: it is for drift review. Keep the note's `category` and `part`: the CLI rejects an update that changes either.
- **Recurrence within this batch:** if a concept matches one you staged from an earlier session in this batch, give it the same `title`, `category` and `part` and no `updates` (the note does not exist yet). Step 6 turns it into an update when it writes.
- **Misconception:** set it only when the *developer* got something wrong and was corrected. The assistant correcting itself is not a misconception, and "incomplete" is not "wrong".

**Rubric.** Grade all four keys 0 to 3 (`level` 0 to 2), writing each `reason` (one line) before its `grade`. Grade `usage`, `gap_cost` and `level` per note as you extract, each note on its own against the anchors: do not rank notes against each other or spread grades, since most notes sharing one grade is fine. Grade `centrality` last, one category at a time, side by side (below). Grade all four: they measure different things, so a high grade on one says nothing about the others. Each `grade` must match its `reason` and the anchors below; reread each pair before you stage it.

| Key | Question | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| `usage` | What share of the project's entry points run through it? | None: context only | One entry point | More than one, under half | Half or more |
| `gap_cost` | What does it cost to recover once the gap shows? | Nothing to fix | A local fix, found at once | A module reworked, or a bug that reaches users but can be undone | Redesign, migration or damage that cannot be undone |
| `centrality` | If AI writes the code, how much does an engineer need this to direct, review and debug it? | A footnote: a detail AI gets right unaided | A detail inside a section | Opens a section | A chapter is built on it |
| `level` | By which level does a typical engineer already know this? | Beginner: taught in a first course or the first months on the job | Mid: learned shipping features for 1-3 years | Senior: learned owning or designing systems (concurrency, failure modes, data safety, evaluation methodology, cross-team tradeoffs) | none: senior is the top |

- Grade the concept at the depth the project hits, not the deepest version of the topic. A project with a composite index needs the leftmost-prefix rule (`usage` 2), not how B-tree pages split (`usage` 0).
- `gap_cost` is about this project's code: what would go wrong here, not in general.
- `usage` counts **entry points**: each command a user, a hook or this skill can invoke, subcommands included. The test suite (`pytest`) counts as one, so test-practice notes are not graded 0. Here there are 21: `transcript`, `validate`, `adr`, `notes`, `course init`, `course session-end` (the hook), `course queue`, `course done`, `course list`, `course check`, `course uncheck`, `course site`, `code tree`, `code files`, `code refs`, `code drift`, `code history`, `quiz record`, `quiz status`, `quiz next`, `pytest`. Count those whose execution passes through the concept, not lines that mention it. `yaml_str` runs in `adr` and `notes`: 2 of 21, so `usage` 2.
- `gap_cost` is one scale, recovery cost. Harm types are examples, not a second scale: style, readability, or a crash or hang seen on first run is usually 1; performance, maintainability, or a wrong result a test or rerun catches is usually 2; a model shape or architecture that cannot meet its requirements, silent wrong data, data loss or a security hole is usually 3. A correctness bug fixed in one line the first time it runs is 1, not 3. A design gap that never throws an error can still be 3.
- Write the `gap_cost` reason as the concrete scenario first (what the dev would get wrong, and how it would surface), then the grade. Two graders who disagree then differ visibly in scenario.
- `centrality` asks what a textbook author asks: where does this sit in the course? Grade it after all sessions are extracted, one category at a time, with every note of that category in view, this batch's and the existing ones: rank them side by side, then grade. At most two notes per category get 3, counting existing notes; if a new note should outrank an existing 3, give it 2 and flag it in review. Frequency is `usage`, not centrality: in React, `useEffect` and context vs a global store both earn 3, though only one appears in every component. Reach (does it carry to other projects) is `part`, not a grade.
- `level` describes the typical engineer at that level, not this user; grade it from the concept itself, not its category. Grade what a typical engineer at that level already knows, not what they should know or how easy it is once told. For a `part: project` note, grade the general skill under the project detail: "the digest keeps only conversation" grades as stripping noise before LLM input. Grade the principle under the syntax, not the syntax itself: Pydantic's `pattern` searches grades as anchoring a validation regex. A tool gotcha that experience does not reliably teach is at least 1. It is independent of `gap_cost`: an obvious concept can still be costly to miss. Examples: the `if __name__ == "__main__"` guard is 0; a negative test must assert why it failed is 1; rating a hold-out set blind to avoid train/test leakage in grader agreement is 3.

Examples from this project:

| Note | `usage` | `gap_cost` | `centrality` | `level` |
|---|---|---|---|---|
| Re-check the disk before writing, since it can change after `notes --check` (TOCTOU) | 1: `notes` only | 3: a second session silently overwrites a note | 3: the core of writing files safely | 2: a failure mode learned owning a system |
| `yaml_str` quotes every frontmatter value | 2: `adr` and `notes` | 2: a title with a colon breaks one note's frontmatter, caught when it is read back | 1: a detail of escaping values in structured text | 1: learned on the job |
| `course queue` sorts by each transcript's first timestamp | 1: `course queue` | 2: sessions extracted out of order, fixed by a rerun | 1: a detail of queue processing | 0: sort by a key |

Code computes importance from these grades; never state a total yourself.

## 4. Check before review

Write each session's payloads to `.lc-course/staged/`:

- Each decision: `.lc-course/staged/<session_id>-decision-<k>.json`, then run `validate --session <session_id> <file>`.
- All concepts as one JSON list: `.lc-course/staged/<session_id>-concepts.json`, then run `notes --check --session <session_id> <file>`.

On errors, fix the payload from the digest and rerun. If a candidate cannot pass without inventing something, drop it and tell the user why.

## 5. Review with the user

Review once, after every queued session is extracted and checked. Show nothing about citations or rubric answers unless the user asks.

1. **Decisions**, one question each, 4 a call: the question holds the title, chosen option, rejected options, and any flag (reverses an ADR). Options: **Keep (Recommended)** or **Reject**; an edit comes back as `Other`. Apply edits to the staged payload, rerun `validate`, and ask about that decision again.
2. **Concept notes are not reviewed** (ADR 0104): their titles come from transcripts, and a user new to the codebase cannot judge them. `notes --check` and `/drift` gate their quality; the user picks topics later with `/select`. Show only the note count per category.
3. Rerun `validate` on every changed decision, and repeat until the user is done. Write nothing before that.

## 6. Write

For each session, in queue order:

1. Check everything before writing anything, so a predictable rejection writes nothing:
   - for each confirmed decision, `validate --session <session_id> <file>`;
   - `notes --check --session <session_id> <file>`. For each `already exists` conflict on a note written earlier in this run, set that concept's `updates` to the note's slug and rerun.
2. For each confirmed decision: `adr --session <session_id> <file>`. Print the path.
3. Run `notes --session <session_id> <file>` once. It writes all notes or none, unless another session changes a note mid-run: then the error lists the notes already written. An empty list writes nothing; skip the call.
4. If a write fails, show the error and stop; do not mark that session or any later one done. Checking first does not make a session atomic: a write can still fail midway (disk error, interrupt), leaving some of its ADRs or notes on disk. Tell the user which files were written.
5. When the session's writes succeed, run `course done <session_id>`.
6. If a new ADR reverses an old one and the user agreed, set the old ADR's `status` to `superseded-by-NNNN`.

End with a summary: per session, the ADRs and notes written; per category, the note count; and the decisions the user dropped. Name the next command: `/learning-curve:code-lessons` if no course exists yet, else `/learning-curve:select` for new sections.
