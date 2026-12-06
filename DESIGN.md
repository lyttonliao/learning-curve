# learning-curve — Design

A Claude Code skill that turns a project's development history into a course, so developers who build fast with AI still retain concepts, tradeoffs and fundamentals.

## 1. Why

- AI use erodes learning. Anthropic skill-formation study (Jan 2026, arXiv 2601.20245): full delegation to AI is fastest but yields the least learning; asking conceptual questions preserves it.
- METR randomized controlled trial (RCT): experienced devs were 19% slower with AI but felt 20% faster.
- GitClear: code churn and duplication up, refactoring down.
- Closest existing tool: codebase-to-course (repo snapshot → course).
- **Differentiator:** the project is the textbook, not the subject. learning-curve extracts the most valuable lessons from what the dev built: the fundamentals and tool knowledge the code depends on, taught through the project's own code, tradeoffs and decisions. A snapshot tool explains the repo; learning-curve teaches what the dev needs to keep building without knowledge gaps.
- **Direction (decided 2026-12-04):** transferable lessons first. A dev building a fitness app should be tested on the frontend and backend concepts that make or break their understanding (why logging a workout needs a transaction), because later work builds on any gap. The project's own decisions (ADRs) are one part of the course, not its spine.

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
- **Chapter** = a full feature (new user-facing capability or subsystem) **AND** at least one ambiguous decision (alternatives weighed in conversation, or multiple agents disagreed).
- **Section** = one topic within a chapter. The LLM splits work into chapters, and each chapter into sections by topic.
- **Phase 0 stopgap (decided 2026-12-03):** until Phase 1 detection exists, the extractor labels each session with one chapter name, reusing an existing name when the session continues that work. The map lives in `docs/course/chapters.json` (session id → chapter). A note's chapters are derived from its `session_ids` through that map, never stored on the note. Phase 1's commit-based detection replaces the labels.
- **Chapters build on each other** (decided 2026-12-04): a chapter can extend an earlier one when it builds on related concepts, so chapters form an order, not independent units. A later chapter's notes may reuse an earlier chapter's categories. Phase 1 records which chapters a chapter extends, and the learning path follows that order.
- **Fixes/enhancements** don't warrant a quiz, unless the change is important.
- Large diff alone is a weak signal. It must be backed by conversation/decisions.
- **Revisited decisions:** a refactor that reverses an earlier decision links as `revisited` on the original decision and feeds the next quiz. Rationale: the first solution is often a quick proof of concept (POC); don't add complexity before value is verified.

### Parts (decided 2026-12-04)

The course splits into three parts. Every concept note belongs to exactly one; every ADR belongs to Project decisions.

| Part | Teaches | Example (fitness app) |
|---|---|---|
| `fundamentals` | Frontend, backend and language concepts that carry to other projects | Transactions, cache invalidation, React render cycle |
| `tools` | How the external libraries, APIs and platforms the code uses behave | Pydantic validator order, Stripe webhook retries |
| `project` | This project's own design choices and their tradeoffs | Why workouts are stored as events, not rows |

Within a part, notes group into categories (§4); a category within a chapter is a section.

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
| `leverage` | How many concepts need it as a prerequisite? (code grades the count) | None | One | Two or three | Four or more |

Example grades:

| Concept | `usage` | `gap_cost` | `leverage` |
|---|---|---|---|
| React reconciliation, in a React frontend | 3: every render, list and state update | 3: index-as-key leaves stale input state in reordered lists | 3: keys, `memo`, effect dependencies (UI and rendering); render profiling (performance) |
| B-trees, in a Postgres backend | 2: every indexed query, though the code never names it | 2: a composite index in the wrong column order gets a sequential scan | 3: column order, range scans, `LIKE 'x%'` vs `'%x'` (data and storage); reading `EXPLAIN` (performance) |

- **importance** = (`usage` + `leverage`) × `gap_cost`, exposure × severity: concept × project, stored on the note. **need** = importance × the learner's gap evidence (`signals`, and AI-written code nobody discussed, open question 21): what quiz priority ranks. A B-tree note matters little to a dev who already knows indexes.
- **Usage counts entry points** (decided 2026-12-06): commands a user, a hook or the skill can invoke, subcommands included; HTTP routes, jobs and pages in other projects; plus the test suite, so test-practice notes are not graded 0 and filtered out (decided 2026-12-06, after the third grader run). A share scales with project size, and a fixed unit stops graders counting one shared helper as one path or as three callers (hold-out note "`include_context=False`": 2 vs 3). This project has 9; `yaml_str` runs in 2, so `usage` 2. Upgrade: code lists the entry points per project instead of the extractor.
- **Gap cost reasons name the scenario first**, then the grade, so disagreement is visible as different scenarios (hold-out "stale schema": one grader saw `validate` reject the payload at once, 1; the other saw Claude misled until then, 2). Calibration comes from anchored examples per level. Where single grades disagree, grade three times and take the median (self-consistency); this cuts random variance at three times the cost, so it is for boundary notes, not every note.
- **Leverage counts strict prerequisites, graded in code** (decided 2026-12-06): the extractor names the note's concept without its tool (`idea`: Pydantic `strict=True` becomes "reject type coercion at a trust boundary", not "type systems"), then lists `dependents`, concepts that cannot be learned without it, at least one in the project's stack. Code counts distinct dependents into a grade with provisional cutpoints 0 / 1 / 2-3 / 4+, refit after live batch 1 so each grade covers about a quarter of real notes. Why: the third grader run gave only 2 and 3, since by analogy any concept reached two of the fixed areas; fixed count ranges chosen in advance (1-3, 4-6) would move the cluster to 1 instead. Scoring the idea rather than the stack keeps the grade stable as `pyproject.toml` grows; the stack only supplies examples. The list stays on the note, so the grade is auditable and refitting needs no re-extraction.
- **Gap cost is one scale**, recovery cost. Harm types are examples, not a second scale: style, readability, or a crash or hang seen on first run is usually 1; performance, maintainability, or a wrong result a test or rerun catches is usually 2; a model shape or architecture that cannot meet its requirements, silent wrong data, data loss or a security hole is usually 3. A correctness bug fixed in one line the first time it runs is 1, not 3. A design gap that never throws an error can still be 3.
- **Reach belongs to `part`** (§1), not importance.
- **Depth follows usage.** Grade, and explain, the concept at the shallowest depth that explains behaviour the project hits: the leftmost-prefix rule when the project has a composite index, not how B-tree pages split.
- **Reliability:** each grade is anchored by the table's columns, and a one-line `reason` is written before each grade. Anchors keep most of the agreement yes/no answers gave; the formula, exposure × severity with `usage` 0 filtered out, lives in code (open question 23).
- **Golden set (2026-12-06):** 20 notes from three sessions of different kinds (`c683d3df` tooling, `f7710491` write safety, `4c397b59` structure), ordered by the dev. Ranking 20 notes cold proved hard; the dev gave a rule instead (project notes first, then tools and fundamentals by how badly a gap bites), corrected the draft it produced (a note with severity 3 but exposure 1 should not lead), and accepted the order exposure × severity gives. Score an extractor by pairwise agreement with this order; grade the sessions twice to measure drift per dimension. Notes that copy a `SKILL.md` example were left out. Stored in `evals/golden-set.json` (titles, explanations, the extractor's grades); the hold-out's reference grades are in `evals/holdout-601fbf50.json`. The order is anchored to one extractor run's grades, so it measures consistency with the dev-approved formula more than blind judgment; the hold-out session `601fbf50` stays the blind check.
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
- **Selection (decided 2026-12-04):** set per part, `manual` or `auto`. `manual`: the user picks the categories to study. `auto`: the AI picks by quiz priority (§4) up to the chapter's question budget. Example: pick Fundamentals by hand, let the AI curate Tools and Project decisions. Auto mode is only as good as the importance ranking, so the importance grades (§4) land first.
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
   - Rubric check (decided 2026-12-03), during the live rerun, before any note from `986bed3c` is written:
     1. Extract `986bed3c` twice, staged only.
     2. Match each extracted note to a golden-set note (§4) by meaning, not title. Record unmatched notes on both sides.
     3. Agreement: matched notes whose computed importance equals the golden level. Drift: matched notes whose level differs between the two runs. Contradictions: answers whose `reason` disagrees with `yes`.
     4. Keep the rubric if agreement is at least 75% of matched notes and drift is at most 2 notes. Otherwise tighten the `SKILL.md` rubric rule and rerun once; add the separate grading call only if it still fails.
     5. Record the numbers under step 7's findings, then write the first run's notes through the normal review.
   - Rubric check result (2026-12-04). Each run was a fresh subagent with no access to this file, extracting `986bed3c` (31,345-char digest) to a staged file:

     | | Run 1 | Run 2 | Run 3 | Run 4 |
     |---|---|---|---|---|
     | Rubric text | original | original | tightened | tightened |
     | Notes extracted | 14 | 19 | 18 | 17 |
     | Golden notes matched | 14 | 15 | 14 | 14 |
     | Agreement | 6 (43%) | 8 (53%) | 10 (71%) | 10 (71%) |
     | Agreement, rubric examples excluded | 4/11 (36%) | 5/11 (45%) | 7/11 (64%) | 7/11 (64%) |
     | Drift between the pair | 3 | | 0 | |
     | Contradictions | 0 | 0 | 0 | 0 |

     - Original text: `core` was yes for anything touching validation ("part of validating model output"), so cross-field validators, nested `Source`, reference by name and the two-direction rule reached 4. `mechanism` was yes for this project's own design choices. The fix (`SKILL.md` Rubric) says `core` is the central technique only, `mechanism` is library or language behaviour only, and dev tooling is not a mechanism.
     - Tightened text: the same 4 misses in both runs. Nested `Source` 2 (golden 3) and mypy 1 (golden 2) come from the fix itself; regex dispatch 3 and one validator per rule 3 (golden 2 each) rely on `fullmatch` and first-raise-stops behaviour, so they meet the mechanism question as written.
     - Verdict: kept the rubric despite missing 75% by one note. Drift 0 means the misses are stable boundary disagreements, not noise, and importance only ranks notes when they outnumber quiz slots. The separate grading call is deferred; upgrade trigger: quizzes surface notes ranked too high or too low.
     - The fix was written after seeing the misses on the scored session itself, so 71% flatters it.
     - Leakage: the `SKILL.md` rubric table uses 4 golden notes as its examples (trust boundary, cross-field validators, `date` shadowing, `requires-python`). The extractor scores them by copying, so the honest figure excludes them: 64% for the tightened text. A blind-rated hold-out session (`601fbf50`) measures the rubric on notes it was never tuned on.
     - Recall is unmeasured: agreement counts only matched notes. Every run missed `.gitignore` hiding committed files, and three of four missed `requires-python` (run 1 read the rubric's all-no example as "not worth a note").
     - Three of four runs first wrote ranges as `L135-L139`; the CLI rejected them and the runs fixed them.
     - The staged runs were deleted. Batch 1 extracts `986bed3c` again with the tightened text, rather than writing run 1's notes, which used the original text.
   - Why notes first: chapter labels and the learning path are not exit criteria, and Phase 1 detection replaces the labels. Until the rerun, sub-steps 1 and 3 run without them: no chapter label, and no learning path after the write.
   - Direction change (decided 2026-12-04, §1): before batch 1, (1) add a required `Concept.part` (`fundamentals` | `tools` | `project`), so batch 1's notes carry it and Phase 2 selection needs no re-extraction; (2) rewrite the `SKILL.md` level 4 question and its example; (3) re-rate the golden set with the dev under the new question; (4) rerun the rubric check, scored on notes the rubric examples do not use. (1) done 2026-12-05.
   - Revised 2026-12-06: (2)–(4) replaced, since the ladder itself was wrong (§4 Importance grades). New order: (a) replace `Rubric` with three graded dimensions (`usage`, `gap_cost`, `leverage`, each a `reason` plus a 0–3 grade) in the model, note frontmatter, `SKILL.md` and tests; (b) the dev ranks pairs from the 16 golden notes; (c) pick a first formula that reproduces that order; (a)–(c) done 2026-12-06, with a new 20-note golden set (§4) replacing the 16 notes, which were too narrow; blind grader check on the 21 hold-out notes (2026-12-06; Opus and Sonnet graders, no access to other grades): with harm-type anchors the two agreed on `gap_cost` for 11/21 notes, splitting on whether a crash seen on first run is "correctness"; with recovery-cost anchors, 19/21. Both now put 14 notes at 1, 7 at 2 and none at 3 (an early CLI session holds no redesign-level gaps). Remaining spread is in `usage` (10/21) and `leverage` (9/21), mostly Opus one point higher on the same notes: a consistent offset, which ranking within one extractor's output tolerates, so the extractor's model stays fixed across a batch. Pairwise order agreement 76%; third run, with entry points, scenario-first reasons and fixed areas: same `part` 19/21, `usage` 19, `gap_cost` 15, `leverage` 18, pairwise order 89%, and both graders give identical grade distributions (the offset is gone). New issues: `leverage` uses only 2 and 3 (any concept maps to two areas by analogy), and test-practice notes get `usage` 0 because tests are not entry points, which the `usage` 0 filter would drop. Fixed the same day: `leverage` counts strict prerequisites in code (§4), the test suite is an entry point, and the 4 notes split on `gap_cost` 1 vs 2 go to median-of-3 with no rule change; (d) rerun the rubric check on the hold-out session `601fbf50`, scoring pairwise agreement and per-dimension drift.
8. **ADR 0001** "From decision log to concept notes", written through the pipeline. A second ADR records the 2026-12-04 direction change.

Deferred: chunking the digest. The largest measured digest is 65,627 chars, which fits one pass. Split at exchange boundaries (a user prompt plus its responses), repeating one exchange across the cut, only when a digest passes about 100,000 chars.

### Later phases
| Phase | Scope | Eval gate |
|---|---|---|
| 1 — Code lessons, then chapters | First: concept notes extracted from the code itself (open question 21), since under the project-as-textbook direction (§1) the gaps sit in AI-written code nobody discussed. Then chapter detection, section authoring (fundamentals, debug drills), git-history backfill with `inferred` ADRs, `revisited` links | Chapter-detector precision/recall on ~50 labeled commit groups; evals in GitHub Actions from here on |
| 2 — Quizzes (`learn`) | Question generation, headless grader via `claude -p`, per-concept rubric, rubric shown after answering | Grader agreement on ~30 hand-graded answers (Cohen's kappa) |
| 3 — Enforcement | `standard` + `strict`, `PreToolUse` gate, gap report, targeted remediation, retest, escape hatch / `knowledge-debt` | Strict ships only if kappa ≥ ~0.6 |
| 4 — Spaced review | 1/3/7/21-day scheduler, frequency config | — |
| 5 — HTML site | Static site from the Markdown course | — |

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
23. **Importance formula.** Decided 2026-12-06: expected loss, importance = exposure × severity = (`usage` + `leverage`) × `gap_cost`, 0–18. Exposure is how often the dev meets the concept, now and in later learning; severity is what breaks when they do not know it. Multiplying needs no hand-picked weight, and a gap that breaks nothing scores 0 however often it shows up. Replaces the plain sum (same day): with the dev ranking the golden notes, a sum let low-severity notes tie high-severity ones, and weighting `gap_cost` ×2 had no reason behind it. Example: "copy the transcript, don't store its path" (1/3/0) scores 3, "deterministic work is code" (3/2/2) scores 10. A note with `usage` 0 is still filtered out at quiz selection (depth rule, §4). Kept in code, so it can change without re-extraction.
24. **Detectability.** FMEA (failure mode and effects analysis) ranks risk by severity × occurrence × detectability. Decided 2026-12-06: no fourth grade. Detectability folds into `gap_cost` as recovery cost: a loud failure is found at once and fixed locally (1); a silent one spreads before anyone sees it (3). A separate grade would apply only to concepts with a failure mode, and design gaps (a model shape that cannot meet its requirements) have none yet still cost a redesign. Found when three blind graders split on `gap_cost` 2 vs 3 for crashes seen on first run: one read "correctness" literally, one asked whether data was lost.
