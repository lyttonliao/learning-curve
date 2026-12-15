# learning-curve — Design

A Claude Code skill that turns a project's development history into a course, so developers who build fast with AI still retain concepts, tradeoffs and fundamentals.

## 1. Why

- AI use erodes learning. Anthropic skill-formation study (Jan 2026, arXiv 2601.20245): full delegation to AI is fastest but yields the least learning; asking conceptual questions preserves it.
- METR randomized controlled trial (RCT): experienced devs were 19% slower with AI but felt 20% faster.
- GitClear: code churn and duplication up, refactoring down.
- Closest existing tool: codebase-to-course (repo snapshot → course).
- **Differentiator:** the project is the textbook, not the subject. learning-curve extracts the most valuable lessons from what the dev built: the fundamentals and tool knowledge the code depends on, taught through the project's own code, tradeoffs and decisions. A snapshot tool explains the repo; learning-curve teaches what the dev needs to keep building without knowledge gaps.
- **Direction (decided 2026-12-04):** transferable lessons first. A dev building a fitness app should be tested on the frontend and backend concepts that make or break their understanding (why logging a workout needs a transaction), because later work builds on any gap. The project's own decisions (ADRs) are one part of the course, not its spine.
- **Core is high-level concepts (decided 2026-12-15):** the course mostly teaches the concepts a dev needs to understand and rebuild the codebase, grouped into chapters by related concept: how the data flows, how to design the models, how to write the tests, how to build the plugin, what each module is responsible for and how to decide where code belongs, and the decisions (ADRs) that shape the features. Fine mechanics (a tool gotcha, a library idiom, a bug a test catches) are footnotes under the concept they serve, not notes of their own. What sets learning-curve apart stays: it teaches along the way, reinforcing the concepts the dev met while writing the code. Why: the step 6 eval of code-lessons kept 6 of 11 notes; the 5 dropped were mechanics (`groupby` adjacency, a negated sort key, `git show` vs `cat-file blob`), true but not what a dev needs to understand how the code works.

## 2. Product

| | |
|---|---|
| Audience | Any solo developer who builds fast but wants retention |
| Scope | Solo only. No team features. |
| Form factor | Claude Code skill that writes a static course. Markdown first, HTML site later. Packaged as a Claude Code plugin, because a bare skill cannot ship hooks. |
| Lifecycle | Backfill from past git history, then grow iteratively. Chapters written as code is written, or when prompted. |
| Activation | Skill should be active from project start, to build context. |
| Dogfooding | Build learning-curve with learning-curve. |

## 3. Course structure

### Chapters
- **Chapter** = one high-level concept a dev needs to understand and rebuild the codebase: how the data flows, how the models are designed, where code belongs. A feature is one kind of chapter (revised 2026-12-15, §1, ADR 0094; was: a full feature, new user-facing capability or subsystem, **AND** at least one ambiguous decision). Why: a feature-only chapter has no home for concepts that span features, such as the data flow or module ownership, and those are what a dev needs to rebuild the code. Chapter detection from commits (Phase 1b) still uses the feature-plus-decision signal to find feature chapters.
- **Section** = one topic within a chapter. The LLM splits work into chapters, and each chapter into sections by topic.
- **Phase 0 stopgap (decided 2026-12-03):** until Phase 1 detection exists, the extractor labels each session with one chapter name, reusing an existing name when the session continues that work. The map lives in `docs/course/chapters.json` (session id → chapter). A note's chapters are derived from its `session_ids` through that map, never stored on the note. Phase 1's commit-based detection replaces the labels.
- **Chapters build on each other** (decided 2026-12-04): a chapter can extend an earlier one when it builds on related concepts, so chapters form an order, not independent units. A later chapter's notes may reuse an earlier chapter's categories. Phase 1 records which chapters a chapter extends, and the learning path follows that order.
- **Fixes/enhancements** don't warrant a quiz, unless the change is important.
- Large diff alone is a weak signal. It must be backed by conversation/decisions.
- **Revisited decisions:** a refactor that reverses an earlier decision links as `revisited` on the original decision and feeds the next quiz. Rationale: the first solution is often a quick proof of concept (POC); don't add complexity before value is verified.

#### Example outline: this repo (agreed 2026-12-15)

The outline the code-lessons skill should produce for learning-curve itself, in reading order. ADRs are cited inside the chapter whose concept they shape.

1. **Data flow.** The hook copies and queues a transcript; `digest` prints it with markers; the model stages JSON; `validate`, `notes` and `adr` check and write it to `docs/`; `course list` reads it back. The code-lessons path: `code tree` and `code files` feed the model, and `code refs` checks its citations. Cites ADR 0091.
2. **Anatomy of a Claude Code plugin.** `plugin.json`, `skills/*/SKILL.md`, `hooks.json`, and CLIs run through `uv`. Why a plugin, not a bare skill: the session-end hook.
3. **Designing the data models.** `models.py` as the trust boundary, `extra="forbid"`, what to validate and what to leave alone, checks that need context injected at validation time, grades stored vs importance computed.
4. **Module responsibilities: where code belongs.** Producers (`transcript`, `code`), models, writers (`concept`, `adr`), CLIs (`notes`, `validate`), state (`course`), helpers (`cli`, `text`). Imports run one way; example: `ba4bfb7` moved `code_context` out of `cli`.
5. **Keeping an LLM honest with citations.** Every claim cites a transcript marker or code ref, and code checks each one before a write.
6. **Writing files safely.** Check every input before writing any file, so a bad batch writes nothing.
7. **The test suite.** What the tests pin, and how they build git repos and transcripts as fixtures.
8. **Grading and choosing what to teach.** Importance grades (§4), the reader's level, and what is dropped as a footnote.
9. **Tech stack.** `uv`, `ruff`, `mypy --strict`, `pytest`, Pydantic v2, and the gate that runs them.

### Parts (decided 2026-12-04)

The course splits into three parts. Every concept note belongs to exactly one; every ADR belongs to Project decisions.

| Part | Teaches | Example (fitness app) |
|---|---|---|
| `fundamentals` | Frontend, backend and language concepts that carry to other projects | Transactions, cache invalidation, React render cycle |
| `tools` | How the external libraries, APIs and platforms the code uses behave | Pydantic validator order, Stripe webhook retries |
| `project` | This project's own design choices and their tradeoffs | Why workouts are stored as events, not rows |

Within a part, notes group into categories (§4); a category within a chapter is a section.

### Openings (decided 2026-12-14)

Teach before quizzing: each chapter and section opens with a walkthrough of the code, generated from the code digest, ADRs and notes at the reader's level, before its concepts and quiz.

- **Chapter opening** (the why): what the feature does for its user, the decisions it made (its ADRs: context, options, choice), and which modules it touches.
- **Section opening** (the how): a map of one module, each function's job, plus one traced flow through it. Example (Phase 1 step 3, `learning_curve/code.py`): `files` prints `<sha>:<path>` and `L<n>` lines, the model cites `<sha>:<path>:L<n>`, and `notes --check` validates it through `line_count`, which reads lines through the same `blob_lines` that numbered the digest.
- Cite a ref (`<sha>:<path>:L<n>`) wherever pointing at the line helps the reader follow the code.
- An opening covers the code its chapter's concept spans, the whole codebase when the concept does (the data flow, which module owns what), and leads into its concepts, not a file-by-file dump (revised 2026-12-15, §1; was: only code the chapter or section teaches).

### Section content
- Teach the fundamentals under the code. Example chain: `SELECT ... FOR UPDATE` → row locks → deadlocks → isolation levels.
- **Debug drills:** given a symptom, where do you look? Goal: never forget how to code and debug.

## 4. Decisions and concept notes

Two kinds of record. Both are validated before anything is written, and both cite their sources. Both directories are committed.

- **Decisions** are Architecture Decision Records (ADRs) at `docs/decisions/NNNN-slug.md`.
- **Concept notes** capture what was learned along the way: concepts, tradeoffs and debug lessons, at `docs/concepts/<slug>.md`. Quizzes and prose are generated from notes and ADRs, never from raw transcripts.

### Decisions (ADRs)

| Field | Values / meaning |
|---|---|
| `status` | `provisional` \| `accepted` \| `superseded-by-NNNN` |
| `context` | Problem and constraints |
| `options_considered` | Alternatives weighed |
| `chosen` | The option taken |
| `tradeoffs` | What was given up |
| `upgrade_trigger` | When the provisional choice stops being good enough |
| `source` | transcript ref \| PR \| commit \| `inferred` (backfilled from history) |

- Decisions backfilled from history are marked `source: inferred`.
- Every decision cites a source (SHA / PR / transcript line) to limit hallucination.
- Candidate: a manual `/decision` command for decisions made outside transcripts.

### Concept notes

| Field | Values / meaning |
|---|---|
| `title`, `kind` | `concept` \| `tradeoff` \| `debug` |
| `explanation` | Just enough detail to write a quiz from (max 600 chars, to tune) |
| `why_it_came_up` | The situation that surfaced it |
| `importance` | Computed in code from three graded dimensions (see Importance grades below), never stated by the LLM as one number. The grades are stored in the note's frontmatter, so the formula can change without an LLM call |
| `signals` | Learning signals, kept apart from importance and derived in code, not extracted: `corrected` (`misconception` is set), `alternative` (`alternatives` is non-empty), `recurred` (more than one `session_ids`). Derived so they can't disagree with those fields. They are the learner's gap evidence and feed quiz priority |
| `session_ids` | Sessions it came up in (a list: concepts recur) |
| `sources` | At least one; transcript refs must point into `session_ids` |
| `alternatives` | Optional |
| `misconception` | Optional: what the dev got wrong, and the correction. The strongest quiz seed |
| `category` | One plain-language topic (e.g. "Validating LLM output"), shared across sessions and chapters. The unit the user reviews and picks for quizzes; a category within a chapter is a §3 section |
| `tags` | Optional free-form labels |

- **Importance** only picks which notes get quizzed when notes outnumber question slots. Structure comes from chapters and sections (§3). A "review all" mode lists every note in section order.

#### Importance grades (decided 2026-12-06)

The importance of a concept to a learner is not one property. Three questions describe the concept in this project; a fourth describes the person. They are graded apart and combined in code.

| Dimension | Question | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| `usage` | What share of the project's entry points run through it? | None: context only | One entry point | More than one, under half | Half or more |
| `gap_cost` | What does it cost to recover once the gap shows? | Nothing to fix | A local fix, found at once | A module reworked, or a bug that reaches users but can be undone | Redesign, migration or damage that cannot be undone |
| `centrality` | If AI writes the code, how much does an engineer need this to direct, review and debug it? | A footnote: a detail AI gets right unaided | A detail inside a section | Opens a section | A chapter is built on it |

Example grades:

| Concept | `usage` | `gap_cost` | `centrality` |
|---|---|---|---|
| React reconciliation, in a React frontend | 3: every render, list and state update | 3: index-as-key leaves stale input state in reordered lists | 3: the rendering chapter is built on it |
| B-trees, in a Postgres backend | 2: every indexed query, though the code never names it | 2: a composite index in the wrong column order gets a sequential scan | 2: opens the indexing section of a query-performance chapter |

- **importance** = (`usage` + `centrality`) × `gap_cost`, exposure × severity: concept × project, stored on the note. **need** = importance × the learner's gap evidence (`signals`, and AI-written code nobody discussed, open question 21): what quiz priority ranks. A B-tree note matters little to a dev who already knows indexes.
- **Usage counts entry points** (decided 2026-12-06): commands a user, a hook or the skill can invoke, subcommands included; HTTP routes, jobs and pages in other projects; plus the test suite, so test-practice notes are not graded 0 and filtered out (decided 2026-12-06, after the third grader run). A share scales with project size, and a fixed unit stops graders counting one shared helper as one path or as three callers (hold-out note "`include_context=False`": 2 vs 3). This project has 9; `yaml_str` runs in 2, so `usage` 2. Upgrade: code lists the entry points per project instead of the extractor.
- **Gap cost reasons name the scenario first**, then the grade, so disagreement is visible as different scenarios (hold-out "stale schema": one grader saw `validate` reject the payload at once, 1; the other saw Claude misled until then, 2). Calibration comes from anchored examples per level. Where single grades disagree, grade three times and take the median (self-consistency); this cuts random variance at three times the cost, so it is for boundary notes, not every note.
- **Centrality is judged per category** (decided 2026-12-07, replacing `leverage`): the model grades where a note sits in the course, against the course's goal (what an engineer needs when AI writes the code), comparing a category's notes side by side, with at most two 3s per category. Why: counting strict prerequisites (`leverage`, 2026-12-06) clustered again in live batch 1, 41 of 60 notes at grade 2, since the extractor listed 2–3 dependents by habit; dropping the dimension (`usage` × `gap_cost`) sinks concepts that are rare but core, such as context vs a global store in React (1 × 3 = 3). Batch 1's 55 notes, re-graded per category and settled by grader run 4 (step 7), spread 5 / 23 / 18 / 9 over grades 0–3, and the largest importance tie fell from 17 notes to 12. Categories stand in for chapters until chapters exist.
- **Model grades are checked by independent graders** (decided 2026-12-07): in evals, two or three graders grade each dimension blind, scored per dimension and by pairwise order; a note gets a reference grade only where they agree, and disagreements go to the dev. In production, median-of-3 on boundary notes (above) covers `centrality` as well as `gap_cost`; grading every note three times waits on measured agreement.
- **Gap cost is one scale**, recovery cost. Harm types are examples, not a second scale: style, readability, or a crash or hang seen on first run is usually 1; performance, maintainability, or a wrong result a test or rerun catches is usually 2; a model shape or architecture that cannot meet its requirements, silent wrong data, data loss or a security hole is usually 3. A correctness bug fixed in one line the first time it runs is 1, not 3. A design gap that never throws an error can still be 3.
- **Reach belongs to `part`** (§1), not importance.
- **Knowledge level** (decided 2026-12-08, ADR 0085, provisional): importance says what a gap would cost, not whether the reader has the gap. The LLM grades a user-independent `level` per note, 0–3: the engineer level expected to know it already (0 beginner, 1 mid, 2 senior, 3 staff+). The user sets their own level in course config; a note whose `level` is below it starts unchecked in `course list`, never dropped (opt-in; was a separate basics list until 2026-12-11). Example: "A negative test must assert why it failed" is `level` 1, so a senior's list shows it unchecked and a beginner's course quizzes it. Selection groups notes by part, then category, ordered by importance, then `gap_cost`, then slug (ADRs 0087, 0088). Anchors and a grader check come before it ranks anything. Question and prose generation take the user's level as input.
- **Depth follows usage.** Grade, and explain, the concept at the shallowest depth that explains behaviour the project hits: the leftmost-prefix rule when the project has a composite index, not how B-tree pages split.
- **Reliability:** each grade is anchored by the table's columns, and a one-line `reason` is written before each grade. Anchors keep most of the agreement yes/no answers gave; the formula, exposure × severity with `usage` 0 filtered out, lives in code (open question 23).
- **Golden set (2026-12-06):** 20 notes from three sessions of different kinds (`c683d3df` tooling, `f7710491` write safety, `4c397b59` structure), ordered by the dev. Ranking 20 notes cold proved hard; the dev gave a rule instead (project notes first, then tools and fundamentals by how badly a gap bites), corrected the draft it produced (a note with severity 3 but exposure 1 should not lead), and accepted the order exposure × severity gives. Score an extractor by pairwise agreement with this order; grade the sessions twice to measure drift per dimension. Notes that copy a `SKILL.md` example were left out. Stored in `evals/golden-set.json`: since 2026-12-08, each rank points to its live note's slug (14 of 20 matched; the 6 unmatched keep title and explanation, most became ADRs), and grades live on the notes. The hold-out's blind dev order (2026-12-08) is in `evals/holdout-601fbf50.json`. The order is anchored to one extractor run's grades, so it measures consistency with the dev-approved formula more than blind judgment; the hold-out session `601fbf50` stays the blind check.
  1. Project: deterministic work is code, only judgment goes to the model; queue sessions at session end, extract later; one category per note, cross-cutting labels in tags; staged JSON on disk is the unit of review; each `except` names only failures possible at that phase; copy the transcript, don't store its path.
  2. Tools and fundamentals: `uv run --project` needs a build system to import the package; circular imports fail on a partially initialized module; raise an exception carrying errors instead of returning a success-or-errors union; `re.fullmatch`, not `re.match`; `extra="forbid"` turns a hallucinated key into an error; rewriting a file in place is not atomic; hooks fail open, user commands fail loudly; a missing validation context silently skips the check; pre-flight predicts all-or-nothing, a transaction guarantees it; the SessionEnd hook gets JSON on stdin; the definition of done sets the order of work; without `parametrize` pytest looks for a fixture; `allowed-tools` is not a sandbox; zsh does not word-split unquoted variables.
- **Ranking across parts:** the dev ranks `project` notes first: they are what only this project can teach and what changing its code needs. Within a part, notes rank by importance.
- **Why not the ladder below:** first-yes-wins put three different measures (reach, dependency, review risk) on one scale. `uv.lock` vs `pyproject.toml` (foundational, pitfall) outranked cross-field validators (mechanism, pitfall), though each had two yes answers, only because reach sat at the top. Reach was also counted twice once `part` existed.

#### Importance rubric (decided 2026-11-27, from the step 2 spike; superseded 2026-12-06 by Importance grades)

**Revised 2026-12-04 (project as textbook):** level 4 now asks whether the note is a fundamental that later learning builds on, not whether it is what this app does. The golden set below was rated under the old level 4 and must be re-rated before the next rubric check; the 2026-12-04 rubric check result (§10 step 7) measured the old question.

Importance measures what the dev needs to know; signals measure where they were weak. Summing the two failed in the spike: `requires-python` scored high on signals alone, and the app's core technique (validated structured output, errors returned for retry) scored lowest because the dev never got it wrong.

The extractor answers three yes/no questions per note, each with a one-line reason written *before* the answer (JSON keys generate in order, so the model reasons first). Code applies them in order, first yes wins:

| Level | Question | Not knowing it means |
|---|---|---|
| 4 foundational | Is it a fundamental that other concepts build on and that carries to other projects? | Every later lesson built on it inherits the gap |
| 3 mechanism | Does the app's code depend on how this works? | You can't change or debug that code |
| 2 pitfall | Would not knowing it let a bug or bad pattern through review? | AI-written mistakes get past you |
| 1 context | None of the above | Nothing is blocked |

Level 3 is the supporting-technology layer that devs relying on AI tend to skip; level 2 is the review skill they need most.

- **Why yes/no answers, not a 1–4 grade:** LLM judges agree more on narrow binary checks than on scales, the reasons make each level auditable, and reordering levels or reweighting quiz priority is a code change with no new LLM call. Code-only rules can't tell core from mechanism; a separate grading call costs about 40% more tokens.
- **Accuracy levers in the prompt:** the app's purpose (§1–2, about 300 tokens; it shows which fundamentals the code leans on), one real example per level from the spike, reason before answer, enum fields.
- **Quiz priority** = f(importance, signals), computed in code. Example: importance 2 with a misconception ranks above a plain 2.
- **Golden set:** the spike's 16 hand-rated notes (session `986bed3c`), confirmed by the dev:
  - 4: validate LLM output at a trust boundary and return errors as JSON
  - 3: cross-field model validators; nested `Source` over an encoded string; `after` vs `before` validators; `Annotated` aliases; model validator errors report at model level
  - 2: mypy checks annotations; `tmp_path`; regex dispatch table with `fullmatch`; one validator per rule; "required only when" has two directions; reference by name; field `date` shadows the type
  - 1: `uv.lock` vs `pyproject.toml`; `requires-python`; `.gitignore` hiding committed files

  Score the extractor by agreement with these levels; grade one session twice to measure drift. Add the separate grading call only if agreement stays below 75% after one prompt fix (§10 step 7).
- **Attribution:** a correction counts as a signal only for whoever made the mistake. The assistant correcting itself is not "the dev was corrected", and "incomplete" is not "wrong".
- **Idempotency:** per session through the queue (`course done`). Per note, the writer never overwrites a slug. A concept seen again updates its note (`updates: <slug>`), not adds one: the writer appends the new `session_ids` and `sources` to the note's own, takes prose from the new payload, and refuses an update that would drop a misconception or alternatives section.

## 5. Quizzes

- **When (decided 2026-12-04):** once enough material has built up, not per session or per chapter. Code decides from written notes: a category is quiz-ready when it holds at least N notes not yet quizzed at or above an importance threshold (N and the threshold to restate on the new grades, open question 22; was importance 3+, N = 4). Low-importance notes never count, so small details don't trigger a quiz. Example: session 1 adds 0 such notes, session 2 adds 2, session 3 adds 3; the category reaches 5 and is ready.
- **Prompt:** a `SessionStart` hook prints one line, e.g. "5 new notes on *Database transactions*: quiz ready, run /learning-curve". Not `SessionEnd`: it runs as the user exits and can show nothing. Readiness counts written notes only, so it waits on the user running the extract-and-review step; upgrade trigger: queues sit unreviewed, then extract in the background at `SessionEnd`.
- **Session boundaries:** `/clear` ends a session (`SessionEnd` fires); `/compact` does not. A user who only ever compacts is never queued; if that shows up, queue the transcript on `SessionStart` with source `compact` too.
- **Format:** open-ended. Covers key concepts, the tradeoffs, reaffirming project decisions, "what breaks if we switched to Y", "what would trigger replacing this".
- **Principle:** if the dev can't answer, they shouldn't continue — tech debt grows where understanding is missing.
- **Selection (decided 2026-12-04):** set per part, `manual` or `auto`. `manual`: the user picks the categories to study, checking a whole category in one step or opening it to toggle single notes; notes below the user's level (§4) start unchecked (revised 2026-12-08, ADR 0086: 143 notes in 14 categories of 2–23; group by section once sections exist). `auto`: the AI picks by quiz priority (§4) up to the chapter's question budget. Example: pick Fundamentals by hand, let the AI curate Tools and Project decisions. Auto mode is only as good as the importance ranking, so the importance grades (§4) land first.
- **Grading:** judged against the concept notes and ADRs + a rubric. Rubric shown *after* answering. Grading runs in a separate headless call (`claude -p` with a fixed rubric), not in the chat.

### Difficulty (config)

| Mode | Behavior |
|---|---|
| `learn` | Quiz offered, no consequence |
| `standard` | Quiz required. Fail → gap report; may continue. |
| `strict` | Must pass (e.g. ≥80%). Fail = hard stop, enforced by a `PreToolUse` hook on `Edit\|Write` reading `.course/state.json`. |

### Frequency (config)
- Every feature chapter (default), every N chapters, or on demand.
- Minimum chapter size.

## 6. Retest design

1. **Grade per concept.** Rubric items map to concept ids.
2. **Gap report** says what was missing — fundamental / tradeoff / rationale — with code lines and ADR links.
3. **Targeted remediation:** a section for failed concepts only.
4. **Retest** only failed concepts, with fresh questions from a new angle (no memorizing).
5. **Spaced review** of passed concepts at 1 / 3 / 7 / 21 days; shorter intervals after a failure.
6. **Escape hatch** (even in strict): after N failures or an explicit override, continue but log `knowledge-debt: <concepts>`, which resurfaces in the next quiz.

The gate is a commitment device for a solo dev, not anti-cheat. The user controls the session and the state.

## 7. Stack

No backend. The user's own Claude session is the model.

### Ships
| Piece | Role |
|---|---|
| `SKILL.md` | Prompts: chapter detection, decision and concept extraction, section authoring, question generation, grading rubric |
| `schemas/` + `validate.py` | JSON schemas + Pydantic validation (`Decision`, `Concept`) of Claude output before writing state |
| `SessionEnd` hook | Copies the transcript and queues the session; no LLM call |
| `PreToolUse` hook | Strict-mode gate |
| Headless grader | `claude -p` with fixed rubric |
| State | `.course/config.yaml`, `.course/state.json`, `.course/chapters/`, `docs/decisions/`, `docs/concepts/` |
| Scheduler | Fixed intervals in plain Python. Swap to the `fsrs` library only if needed. |
| Retrieval | None. Filter notes by session, tag or chapter, and use Claude Code's Grep/Read. Add search only when notes outgrow one request. |

### Dev-only (author)
- pytest eval harness:
  - ~50 hand-labeled commit groups → chapter-detector precision/recall.
  - ~30 hand-graded answers → grader agreement (Cohen's kappa). Below ~0.6 means the strict gate is not trustworthy.
- Evals run in GitHub Actions on prompt changes.

### Author learning goals
Prompt engineering, structured outputs, context engineering, LLM-as-judge, evals, Claude Code hooks and headless mode.

## 8. Dropped for now

Future hosted-tier project: embeddings / vector DB, fine-tuning / distillation, XGBoost recall model, MCP server, Prometheus metrics, hosted tier.

Note: local retrieval could ship inside a skill. Only fine-tuning and shared indexes need hosting.

## 9. Risks

| Risk | Mitigation (as decided) |
|---|---|
| Hallucinated decisions | Cite sources: SHA / PR / transcript line |
| Token cost on user's plan | Prompt efficiency is a feature |
| Grading too lenient / strict | Grader-agreement eval (kappa ≥ ~0.6 before trusting strict) |
| Decisions made outside transcripts are lost | Candidate `/decision` command |
| Transcripts expire before capture (`cleanupPeriodDays`, default 30) | `course init` + the `SessionEnd` hook, active from project start |

## 10. Roadmap (proposed)

Status: proposed, not yet accepted. Ordering principle: each phase is usable on its own, and dogfooding starts in Phase 0.

### Phase 0 — Decision log and concept notes
**Goal:** capture decisions and concepts from day one. The skill must be active from project start, and decisions are the input every later phase consumes.

In scope:
- Plugin layout: `.claude-plugin/plugin.json`, `skills/learning-curve/SKILL.md`, `skills/decision/SKILL.md`, `hooks/hooks.json`, `learning_curve/` (Python package), `schemas/`, `tests/`, `pyproject.toml`. Scripts run via `uv run --project ${CLAUDE_PLUGIN_ROOT}`, so `uv` is a user requirement.
- Pydantic `Decision` model + exported JSON schema, matching the §4 fields.
- `learning_curve.validate`: validates Claude's JSON output before anything is written.
- `learning_curve.transcript`: digest of a transcript — conversation text only, keyed by JSONL line for citations. Measured: 1,951,074 → 65,627 chars (about 16k tokens). Each entry has an 8,000-char head+tail guard; no real entry in 4 sessions exceeded it.
- Pydantic `Concept` model and note writer: validated concept → `docs/concepts/<slug>.md`, never overwriting.
- ADR writer: validated decision → `docs/decisions/NNNN-slug.md` (next free number, slugified title).
- `SessionEnd` hook: preserves context, spends no tokens. It copies the transcript to `.course/transcripts/<session_id>.jsonl` and appends `{session_id, ended_at}` to `.course/staged/queue.jsonl`.
  - The copy matters because deferred extraction must not lose context: Claude Code deletes old transcripts (`cleanupPeriodDays`, default 30).
  - `.course/transcripts/` is gitignored: transcripts may contain secrets.
- Deferred extraction (`SKILL.md`): the queue is drained in-session, the next time the skill runs or before any chapter is generated, whichever comes first. Claude extracts candidate decisions and concept notes with transcript line refs, and the CLI checks them. The user confirms/edits/rejects each decision; concept notes are reviewed by category (see "Category review" below). Only confirmed ones are written.
- `/decision` command: manual entry for decisions made outside transcripts.
- pytest: model validation (good + bad payloads), ADR numbering/rendering, hook copy + queue append, digest.

Tradeoff: defer extraction rather than run `claude -p` in the hook. No hidden token spend at every session end, and several sessions can be extracted in one pass. Cost: candidates aren't ready until the next run, and the user confirms them with a less fresh memory. Upgrade trigger: confirmations become unreliable because too much time passes between session and review.

Out of scope: chapter detection (Phase 0 uses the §3 stopgap), backfill, quizzes, grader, gate, scheduler, evals, `.course/config.yaml`, `.course/state.json`.

**Exit criteria:** learning-curve's own design decisions exist as ADRs in `docs/decisions/`, and concept notes from its own sessions exist in `docs/concepts/`, written through the skill (staged flow and `/decision` each used at least once).

#### Revised plan (2026-11-26)

Built: `Decision` + `validate`, ADR writer, `course` queue + `SessionEnd` hook config, transcript digest, `Concept` model + note writer. Order from here:

1. **Start capturing.** Done 2026-11-27: `course init` run here, `SessionEnd` hook registered in `.claude/settings.local.json` (via `$CLAUDE_PROJECT_DIR`, since the plugin is not installed; remove at step 6), and the 6 existing transcripts backfilled. Backfill only reaches sessions inside `cleanupPeriodDays` (default 30); a `course backfill` subcommand is a candidate for step 4 or 6.
2. **Extraction spike, by hand.** Done 2026-11-27 on session `986bed3c` (31,345-char digest): 17 notes, all valid against `Concept`. Findings:
   - **Citations:** a digest `L<n>` marks a whole message, up to about 60 lines. The first pass cited 18 refs that were well-formed but pointed at digest file lines, not entry markers, and the schema accepted all 18. Format checks are not enough.
   - **Count:** 17 notes from one mid-size session, so the placeholder cap of 15 is tight.
   - **`explanation`:** 186–473 chars; the 600 cap never bound. Keep it.
   - **`kind`:** 11 concept, 3 tradeoff, 3 debug. Plausible.
   - **Importance:** the summed-facts rubric conflated importance with weakness; replaced by the §4 Importance rubric.
   - **Duplicates:** "merge near-duplicates" is too vague. Rule: merge two notes only when one quiz question would test both (the `fullmatch` note merged into the regex dispatch note; three validator notes stay apart).
3. **Schema fixes from the spike.** Check each transcript `L<n>` is an entry marker in the digest; replace `importance` with the three rubric answers plus computed level, and add `signals`; the `updates: <slug>` path for a recurring concept.
4. **Notes CLI** taking a list of concepts (generic payload loader shared with `validate` and `adr`). Done 2026-12-01: `python -m learning_curve.notes --session <id>` validates refs against that session's digest, rejects concepts lacking the session, and pre-flights every write so a payload writes all notes or none.
5. **Skills** (guide Step 5), rewritten to extract both kinds. The extraction prompt lives here: the merge rule, the app's purpose, and one rubric example per level (§4). Done 2026-12-02: `skills/learning-curve/SKILL.md` (one session at a time: digest, extract, `validate` / `notes --check`, user review, write, `course done`) and `skills/decision/SKILL.md`; added `notes --check` and a `commit` source kind. Untested until step 6.
6. **Plugin manifest + live test** (guide Step 6). Done 2026-12-03: `.claude-plugin/plugin.json`; `${CLAUDE_PLUGIN_ROOT}` substitutes in skill bodies and the hook; the hook imports the package without `PYTHONPATH`; the local SessionEnd hook is removed. Findings from the first live run (session `986bed3c`, 39 digest entries):
   - **Volume:** 3 decisions and 9 notes from one session, about 150 to confirm for the 14 queued. Per-note review does not scale, and most notes were implementation detail the user would not pick to study.
   - **Order:** a backfill queues every session in one go, so `ended_at` says nothing about age. `course queue` now sorts by each transcript's first `timestamp`, and fails on a missing or unreadable one.
   - **Rubric:** 2 of 9 notes had a `reason` contradicting its `yes`.
   - **Rule break:** the model `grep`ped raw transcripts to sort sessions itself.
7. **Category review** (decided 2026-12-03). Extract every note, then let the user steer by category instead of confirming notes one by one:
   1. For each queued session, in `course queue` order: digest, label its chapter (§3 stopgap), extract every decision and note into `.course/staged/`, check them. Each note carries a `category`, reusing existing category names.
   2. One review across the whole batch, while everything is still staged: the user sees categories (note count, chapters), never citations or rubrics, and renames, merges or drops them. Edits apply to the staged payloads, so no delete or rewrite CLI is needed. Decisions are still confirmed one by one: there are few, and an ADR asserts a choice the user made.
   3. Write, `course done`, then show the learning path: every category, ordered prerequisites first, each with its chapters and one line on why it matters. Code gathers the facts (`course path`); the model orders them.
   - Tradeoff: a wrong but well-cited note is written without the user seeing it. The CLI still checks schema and citations, and a dropped category takes its notes with it. Upgrade trigger: quizzes surface notes the user calls wrong.
   - Quiz customization (picking categories for a quiz) waits for Phase 2; Phase 0 only shows the path.
   - Steps (reordered 2026-12-03, notes first): `Concept.category` (done); category drift guard; `SKILL.md` rewrite; live rerun on the backlog, writing real ADRs and notes (meets the Phase 0 exit criteria, and answers open question 17). Then `course chapter` (`docs/course/chapters.json`) and `course path`, only if the written notes show a need.
   - Why notes first: chapter labels and the learning path are not exit criteria, and Phase 1 detection replaces the labels. Until the rerun, sub-steps 1 and 3 run without them: no chapter label, and no learning path after the write.
   - Rubric check on the old yes/no ladder (2026-12-04, superseded): four fresh extractions of `986bed3c` agreed with the golden level on 43–71% of matched notes (36–64% excluding notes the `SKILL.md` examples copied), drift 0–3, no contradictions. Lessons kept: score on notes the rubric examples do not use, keep a blind hold-out (`601fbf50`), and recall is unmeasured (every run missed `.gitignore` hiding committed files). Full numbers in git history.
   - Direction change (decided 2026-12-04, §1): before batch 1, (1) add a required `Concept.part` (`fundamentals` | `tools` | `project`), so batch 1's notes carry it and Phase 2 selection needs no re-extraction; (2) rewrite the `SKILL.md` level 4 question and its example; (3) re-rate the golden set with the dev under the new question; (4) rerun the rubric check, scored on notes the rubric examples do not use. (1) done 2026-12-05.
   - Revised 2026-12-06: (2)–(4) replaced, since the ladder itself was wrong (§4). Done: (a) `Rubric` = `usage`, `gap_cost`, `leverage` in model, frontmatter, `SKILL.md` and tests; (b) dev-ranked 20-note golden set (§4); (c) formula importance = (`usage` + `leverage`) × `gap_cost` (open question 23).
   - Blind grader runs on the 21 hold-out notes (Opus vs Sonnet, no access to other grades; `evals/grader-runs/`), agreement on `part` / `usage` / `gap_cost` / `leverage`, then pairwise order:

     | Run | Change | part | usage | gap_cost | leverage | Pairwise |
     |---|---|---|---|---|---|---|
     | 1 | harm-type anchors | 18 | 15 | 11 | 15 | 81% |
     | 2 | recovery-cost anchors | 20 | 10 | 19 | 9 | 76% |
     | 3 | entry points, scenario-first reasons, fixed areas | 19 | 19 | 15 | 18 | 89% |

     Run 2 split on whether a first-run crash is "correctness" until recovery cost replaced harm types; its remaining spread was Opus one point higher (fixed offset), gone by run 3, where both graders gave identical distributions. Run 3 issues, fixed 2026-12-06 (§4): `leverage` used only 2 and 3, now strict prerequisites graded in code; test-practice notes got `usage` 0, now the test suite is an entry point; 4 notes split on `gap_cost` 1 vs 2 go to median-of-3.
   - Live batch 1 (2026-12-07): 5 sessions, 26 ADRs and 55 notes written (60 extracted, 5 recurrences as updates); the dev dropped 2 decisions as too minor. `leverage` clustered at 2 and was replaced by `centrality` (§4).
   - Grader run 4 (2026-12-07): Opus and Sonnet graded batch 1's `centrality` blind, per category, against the extractor's non-blind grades. Opus vs Sonnet: exact 45/55, within one 55/55, pairwise order 99%, 9 shared 3s; extractor vs Opus 40/55 and 94%, vs Sonnet 32/55 and 90%. All three gave 3 to the same 8 notes, so the extractor's 3s were not expectation bias; the extractor was harsher on footnotes (four 0s both graders raised to 1 or 2). Final grade = median of the three, which equals the graders' grade wherever they agree; no grader is weighted higher until one is scored against the dev's own labels. 15 notes changed. Agreement shows reliability only: all three share one model family and one set of anchors.
   - Grader run 5 (2026-12-08), step (e): no re-extraction was needed, since the live batches had already extracted all four eval sessions in the new shape. Three blind graders (two Opus, one Sonnet; `evals/grader-runs/run5-*`) graded all three dimensions for the 51 live notes of those sessions, then each source's importance order was scored by pairwise agreement (ties left out) against the dev's orders. Golden set (14 matched notes, 28 pairs): grader median 90%, extractor 75%. Hold-out (dev ranked 11 notes blind, titles only): extractor 68%, median 59%; one note, "A negative test must assert why it failed", caused most reversals: every source gave it importance 8, and the dev ranked it last as below the target audience's knowledge bar, not as unimportant (open question 25). With it left out: extractor 88%, median 75%. Each source wins one set, so live grades are kept, and median-of-3 stays for boundary notes only. Grader agreement: Opus vs Opus 92% pairwise, Sonnet 80–85%; the extractor graded `centrality` one lower than the median on 18 of 51 notes, as in run 4.
8. **ADR "From decision log to concept notes"**, written through the pipeline, plus one for the 2026-12-04 direction change. Done: batch extraction wrote both as ADR 0030 ("Extract structured concept notes, not only a decision log", transcript-cited) and ADR 0070 ("The project is the textbook"); 0001 went to an earlier decision.

Deferred: chunking the digest. The largest measured digest is 65,627 chars, which fits one pass. Split at exchange boundaries (a user prompt plus its responses), repeating one exchange across the cut, only when a digest passes about 100,000 chars.

### Later phases
| Phase | Scope | Eval gate |
|---|---|---|
| 1 — Code lessons, then chapters | First: concept notes extracted from the code itself (open question 21), since under the project-as-textbook direction (§1) the gaps sit in AI-written code nobody discussed. Then chapter detection, section authoring (fundamentals, debug drills), git-history backfill with `inferred` ADRs, `revisited` links | Chapter-detector precision/recall on ~50 labeled commit groups; evals in GitHub Actions from here on |
| 2 — Quizzes (`learn`) | Question generation, headless grader via `claude -p`, per-concept rubric, rubric shown after answering | Grader agreement on ~30 hand-graded answers (Cohen's kappa) |
| 3 — Enforcement | `standard` + `strict`, `PreToolUse` gate, gap report, targeted remediation, retest, escape hatch / `knowledge-debt` | Strict ships only if kappa ≥ ~0.6 |
| 4 — Spaced review | 1/3/7/21-day scheduler, frequency config | — |
| 5 — HTML site | Static site from the Markdown course | — |

### Phase 1 plan (2026-12-13)

**1a — Code lessons** (ADR 0072, open question 21). Each step ends with the gate green and its own commit.

1. **`code` source kind.** Done 2026-12-13. `Source.kind` gains `code`, ref `<sha>:<path>:L<n>[-<m>]`: pinned to a commit like a GitHub permalink, so edits never make it drift; the cost is a longer ref that shows old code. `session_ids` becomes optional; a note with a transcript source must still list its session. Done: model, committed schema and tests updated.
2. **Code-ref check.** Done 2026-12-13 (`--session` made optional instead of adding `--code`): the cited path exists at that commit (`git cat-file blob <sha>:<path>`) and the line range fits inside it, the code twin of the transcript `markers` context. Done: a bad path or out-of-range line is rejected before any write.
3. **Code digest.** Done 2026-12-14 as two passes (language-agnostic, no entry-point detection): `code tree` lists paths at a commit, the model picks key files, `code files <path>...` prints them line-numbered under `<sha>:<path>` headers; over 100,000 chars is rejected, not chunked, so the model asks for fewer files. Reads committed code only, so the skill must tell the dev to commit first. All of `learning_curve/*.py` is 44,228 chars. Planned: `learning_curve.code` prints the file tree plus line-numbered key files (entry points as in §4 `usage`, test suite included), chunked past about 100,000 chars. Done: this repo's digest fits the budget and every line it shows is citable.
4. **Skill.** Written 2026-12-14 (`7507e78`): stops on uncommitted changes, runs `code tree` then `code files`, reuses the `learning-curve` rubric by reference, cites commit messages as the only rationale source, and writes notes only (no ADRs: code shows no alternatives). A hand-written code-only note passed `notes --check` without `--session`, and a past-end ref was rejected; the skill's own output is checked in the step 6 live run. Planned: `skills/code-lessons/SKILL.md`: no `misconception` (code never shows the dev's mistake); rationale only where a commit message gives it; existing slugs passed in so recurrences go through `updates`. Done: its output passes `notes --check`.
5. **Openings** (ADR 0093, §3 Openings). Generate a chapter opening (the why: feature, its ADRs, modules touched) and a section opening per section (the how: module map, each function's job, one traced flow) from `code files`, ADRs and notes, at the reader's level. Every `<sha>:<path>:L<n>` ref in an opening is checked through `code_context` before it is written, as note refs are. Decided 2026-12-14: openings are plain Markdown at `docs/course/<chapter-slug>/chapter.md` and `docs/course/<chapter-slug>/<section-slug>.md` (slugs named by hand until chapter detection in 1b); no Pydantic payload, since an opening is prose with no fields to validate. A `code refs <file>...` subcommand finds every code ref with the existing `code` ref pattern and validates each as a `Source` with `code_context`, so openings and notes share one check. The code-lessons skill gains an openings step after notes, reusing the digest already read. Done: openings for this repo's Phase 1 chapter pass the ref check, and the dev judges each section opening teaches the code before its concepts. Done 2026-12-14: `code refs` (loose candidate scan, each ref validated as a `Source`, so short SHAs, `L0`, `HEAD` and a dangling `L20-` fail loudly), the code-lessons openings step, and `docs/course/code-lessons/` (chapter plus `code-digest` and `code-refs` sections) passing `code refs`. Smoke-test lesson: an opening that shows an invalid ref as an example must name its parts separately, or the check rejects it.
6. **Live run + eval gate.** Run on this repo; the dev marks each note real lesson, duplicate, or invented rationale, and each opening clear or not. Done: precision (share of notes kept) recorded here.
7. **Drift review on code change.** Code gathers the facts, the model judges, as in step 7 of the revised plan. Code lists notes whose cited file changed since the ref's commit (`git diff --quiet <sha> HEAD -- <path>` fails) with that diff; the model decides per note: lesson unchanged (re-cite at `HEAD`), lesson changed (rewrite via `updates`), or lesson gone (flag for the dev). Whether a diff changes a concept is a judgment call, not a text check. Done: a renamed function, a changed tradeoff and a deleted feature each get the right verdict on this repo.

**1b — Later:** chapter detection (eval gate in the table above), git-history backfill with `inferred` ADRs (open question 8), `revisited` links. Planned once 1a ships.

## 11. Open questions

Gaps noticed while writing this. Not decided.

1. **Phases.** Proposed in §10. Accept or revise?
2. **Pass threshold for `standard`.** Strict uses e.g. ≥80%; does standard use a threshold to trigger the gap report?
3. **Escape-hatch N.** How many failures before the hatch opens? Configurable?
4. **Minimum chapter size.** Measured in what — sections, commits, lines, decisions?
5. **"Shorter after failure" intervals.** Exact schedule?
6. **ADR status transitions.** Who/what moves `provisional` → `accepted`? Who sets `upgrade_trigger` for inferred ADRs?
7. **Agent disagreement signal.** How is "multiple agents disagreed" detected from transcripts?
8. **Backfill scope.** How far back in git history, and what token budget for a first run on a large repo?
9. **SessionEnd staging.** Decided in §10: hook copies transcript + queues it; extraction deferred. Size: 8,000-char per-entry guard; chunk past about 100,000 chars per digest (see the revised plan).
10. **Quiz records.** Where are answers, grades and concept states stored — all in `.course/state.json`?
11. **`/decision` command.** Proposed in §10: in, Phase 0.
12. **HTML site.** What triggers moving from Markdown to HTML?
13. **"Important" fixes/enhancements.** What makes a fix or enhancement important enough for a quiz? Where in the course does a fix/enhancement go — into the matching topic section of its chapter?
14. **Draining trigger.** Partly decided 2026-12-04: the same `SessionStart` hook that announces quiz readiness (§5). Nothing prompts the user to run the review, so the queue can sit unread. Candidate: a `SessionStart` hook that prints one line ("N sessions staged — run /learning-curve") when the queue is non-empty.
15. **`/decision` citations.** Decided: `/decision` cites only a PR or commit the user names. The live session's transcript is still growing and is not archived until SessionEnd, so no line ref into it can be checked against digest entry markers; a decision made in the session is extracted by `/learning-curve` after the session ends. `${CLAUDE_SESSION_ID}` is no longer used in skills.
16. **Concept merging.** How does the extractor match a new concept to an existing note: by title, by tags, or by showing it the list of note titles?
17. **Notes per session.** What cap? 15 was already exceeded by one 31k-char session, but that session built the schema itself and is one sample, not a target. Note count follows a session's content, not its length (a long debug session can hold 4 concepts, a short design session 20), so a cap that scales with digest size would pad one and cut the other. Plan: step 4 ships with no cap; in step 6, run unrestrained extraction on 4–5 sessions of different kinds (design, debug, small fixes) and record notes, digest chars, and notes cut by hand; then set a fixed cap at about twice the highest legitimate count, as a runaway guard. Scale it with digest size only if counts track length. The 600-char `explanation` held every spike note.
18. **Quiz selection.** When notes outnumber questions: quiz priority ranks need = importance × gap evidence (§4), decided in shape, not in weights. Are the grades stable across runs? Measure per-dimension drift and pairwise agreement against the golden set.
19. **Quiz config.** Question count, and pass thresholds per concept, chapter and quiz. Deferred until the note schema settles.
20. **Review log.** Each confirm, edit or reject in the `learning-curve` review is a human label on one extractor output: rejects give precision, edits (before and after) show where the prompt failed. Store them (e.g. `.course/reviews.jsonl`) as eval data for the prompt and later the quiz generator. Build after the step 6 live run shows which fields matter.
21. **Code-only courses.** (Moved to the start of Phase 1, 2026-12-04: transcripts only hold what was discussed, so code the AI wrote unprompted yields no notes.) A repo with no transcripts (finished, or started before the plugin) still needs a course. Needs a `code` source kind (`path:L<n>`), `session_ids` optional when every source is code or commit, and the file tree plus key files as input instead of a digest. Weaker than transcripts: no `misconception` (code never shows the dev's mistake), `corrected` and `recurred` never fire, and rationale exists only where commit messages give it, so notes are `inferred` and the review guards against invented rationale. Phase 1, beside git-history backfill.
22. **Quiz readiness breakpoint.** §5 counts notes at or above an importance threshold per category (was 3+, N = 4; to restate on the new grades). What N gives enough material for a quiz without waiting too long? Measure after batches 1–3: per category, how many 3+ notes accumulate per session, and at what count the dev judges a category worth a quiz.
23. **Importance formula.** Decided 2026-12-06: expected loss, importance = exposure × severity = (`usage` + `centrality`) × `gap_cost`, 0–18 (`leverage` until 2026-12-07). Exposure is how often the dev meets the concept, now and in later learning; severity is what breaks when they do not know it. Multiplying needs no hand-picked weight, and a gap that breaks nothing scores 0 however often it shows up. Replaces the plain sum (same day): with the dev ranking the golden notes, a sum let low-severity notes tie high-severity ones, and weighting `gap_cost` ×2 had no reason behind it. Example (`usage`/`gap_cost`/`centrality`): "exclusive-create mode closes the check-then-write race" (2/3/3) scores 15, "normalize a slug again after truncating it" (2/1/0) scores 2. A note with `usage` 0 is still filtered out at quiz selection (depth rule, §4). Kept in code, so it can change without re-extraction.
24. **Detectability.** FMEA (failure mode and effects analysis) ranks risk by severity × occurrence × detectability. Decided 2026-12-06: no fourth grade. Detectability folds into `gap_cost` as recovery cost: a loud failure is found at once and fixed locally (1); a silent one spreads before anyone sees it (3). A separate grade would apply only to concepts with a failure mode, and design gaps (a model shape that cannot meet its requirements) have none yet still cost a redesign. Found when three blind graders split on `gap_cost` 2 vs 3 for crashes seen on first run: one read "correctness" literally, one asked whether data was lost.
25. **Knowledge bar.** Importance measures what a gap would cost, not whether the audience has the gap, so a concept every senior knows can still score high and take a quiz slot ("A negative test must assert why it failed", importance 8, ranked last by the dev in grader run 5). The same signal came up twice before: the dev rated 17 of 21 hold-out notes the lowest level (2026-12-04), and a batch 4 note says most trivia notes should not exist. Decided 2026-12-08 (ADRs 0085, 0086; §4 Knowledge level, §5 Selection): the LLM grades a user-independent `level` per note (the engineer level expected to know it already); the user picks their own level in course config; code routes notes below it to an opt-in basics list instead of dropping them; before a course is generated, the user picks categories and unchecks notes they know; question and prose generation take the user's level as input.
