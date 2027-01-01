# learning-curve — Design

A Claude Code plugin that turns a project into a course, so developers who build fast with AI still learn the concepts, tradeoffs and fundamentals their code depends on.

This file states the current design. Why each choice was made lives in its ADR (`.lc-course/docs/decisions/`, gitignored like the rest of the course: one reader's record, ADR 0109); how the design got here lives in git history.

## 1. Why

- AI use erodes learning. Anthropic skill-formation study (Jan 2026, arXiv 2601.20245): full delegation to AI is fastest but yields the least learning; asking conceptual questions preserves it.
- METR randomized controlled trial (RCT): experienced devs were 19% slower with AI but felt 20% faster.
- GitClear: code churn and duplication up, refactoring down.
- Closest existing tool: codebase-to-course (repo snapshot → course).
- **Differentiator:** the project is the worked example, not the syllabus. A snapshot tool explains the repo. learning-curve teaches the domains the repo is built on (Claude Code plugins, data validation, safe file writes), then shows how this repo implements each one, and teaches along the way, from the dev's own sessions.
- **Direction (2026-12-17, ADR 0095; supersedes 0094):** a chapter teaches one topic in general, from cited sources, then maps it onto the repo. Tailoring chapters to the repo's own structure taught the code but not the domain behind it. Fine mechanics (a tool gotcha, a library idiom) are footnotes under the concept they serve.

## 2. Product

| | |
|---|---|
| Audience | Any solo developer who builds fast but wants retention |
| Scope | Solo only. No team features. |
| Form factor | A Claude Code plugin (skills, a `SessionEnd` hook, a Python CLI) that writes a static Markdown course. HTML site later. |
| Lifecycle | Capture from project start; build the course from code and sessions as the project grows. |
| Dogfooding | learning-curve is built with learning-curve. |

## 3. Course structure

### Chapters and sections

- **Chapter** = one topic: a domain or technology the repo relies on. **Section** = one concept under that topic.
- Each concept is taught in general first, from official docs where they exist and otherwise from credible educational sources (textbooks, course material), each cited. Then an **In this repo** part shows how the repo implements it, with code refs and the ADRs that shaped it.
- Scope covers what the engineer needs, not only what the repo uses: a plugin chapter covers subagents and MCP servers even if the repo ships neither, briefly, and goes deep where the repo has code to show.
- A final **capstone** chapter covers how the app fits together: its data flow, which module owns what, and where new code belongs.
- Chapters form an order: a later chapter can build on an earlier one's concepts.
- A refactor that reverses an earlier decision links as `revisited` on the original ADR and feeds the next quiz.

Outline for this repo (2026-12-17):

| # | Chapter | Concepts |
|---|---|---|
| 1 | Building Claude Code plugins | manifest and layout; skills; subagents; hooks; MCP servers; marketplaces; testing and debugging |
| 2 | Trusting LLM output | structured output; validate then retry; grounding claims in citations; citing code at a commit |
| 3 | Data validation with Pydantic | models and types; field vs model validators; validation context; strict vs lax; schema export |
| 4 | Building Python CLIs | subcommands vs flags; exit codes; stdout for data, stderr for errors; `python -m` entry points |
| 5 | Safe file writes | create-or-fail; all-or-nothing batches; append-only logs; torn writes; check-then-act races |
| 6 | Testing with pytest | fixtures; testing a CLI in-process; proving a test fails |
| 7 | Evaluating LLM output | rubrics; reliability vs validity; inter-rater agreement; calibration bias |
| 8 | Python project tooling | `uv` and lock files; ruff; mypy strict; one gate command |
| 9 | Capstone: how learning-curve fits together | data flow; module responsibilities; where code belongs |

### Openings

Teach before quizzing (ADR 0093). Openings are plain Markdown at `.lc-course/docs/course/<chapter>/chapter.md` and `.lc-course/docs/course/<chapter>/<section>.md`.

- **Chapter opening** (the why): the topic, what it is made of, each part with its code and the ADRs that shaped it, and the sections in reading order.
- **Section opening** (the how): the concept and why to use it, then the repo's own code, shown in blocks titled `<sha>:<path>:L<n>` and explained, then steps to write a new one here and an exercise. A reader should be able to write the thing without opening the docs or the cited files.
- A chapter covers the tasks a developer does with its technology, basics first; notes lean towards quirks, so they do not make the outline alone.
- `code refs <file>...` validates every code ref in an opening with the same check notes use. It also fails a section whose In this repo part shows no code, a block that differs from its cited lines, and note links off the `Notes:` line `/quiz` reads.

### Parts

Every concept note belongs to one part; every ADR belongs to Project decisions.

| Part | Teaches | Example (fitness app) |
|---|---|---|
| `fundamentals` | Concepts that carry to other projects | Transactions, cache invalidation, React render cycle |
| `tools` | How the libraries, APIs and platforms the code uses behave | Pydantic validator order, Stripe webhook retries |
| `project` | This project's own design choices and their tradeoffs | Why workouts are stored as events, not rows |

Within a part, notes group into categories.

### Section content

- Teach the fundamentals under the code. Example chain: `SELECT ... FOR UPDATE` → row locks → deadlocks → isolation levels.
- **Debug drills:** given a symptom, where do you look?

## 4. Records: decisions and concept notes

Both are validated before anything is written, both cite their sources, and both are committed. Quizzes and prose are generated from them, never from raw transcripts.

### Sources

Every record cites at least one source, checked in code before a write:

| Kind | Ref | Checked |
|---|---|---|
| `transcript` | `<session_id>:L<n>[-<m>]` | Lands on an entry marker of that session's digest |
| `code` | `<sha>:<path>:L<n>[-<m>]` | File exists at the commit; range fits inside it |
| `commit`, `inferred` | SHAs | Format |
| `pr` | `#<n>` or URL | Format |
| `doc` (planned, ADR 0096) | URL plus a section (heading anchor, or chapter/section of a book), plus access date | Format; no line numbers, pages change |

### Decisions (ADRs)

`.lc-course/docs/decisions/NNNN-slug.md`. Fields: `title`, `date`, `status` (`provisional` | `accepted` | `superseded-by-NNNN`), `context`, `options_considered` (2+), `chosen`, `tradeoffs`, `upgrade_trigger` (provisional only), `source`. Decisions backfilled from history are `inferred`. `/decision` records one made outside a transcript, citing a PR or commit.

### Concept notes

`.lc-course/docs/concepts/<slug>.md`: what was learned along the way.

| Field | Meaning |
|---|---|
| `title`, `kind` | `concept` \| `tradeoff` \| `debug` |
| `explanation` | Enough to write a quiz from, max 600 chars |
| `why_it_came_up` | The situation that surfaced it |
| `category`, `part` | Plain-language topic shared across sessions; §3 part |
| `rubric` | Graded `usage`, `gap_cost`, `centrality`, `level`, each with a reason written first |
| `session_ids`, `sources` | Sessions it came up in (empty for code-only notes); at least one source |
| `misconception` | Optional. A misconception is the strongest quiz seed |
| `tags` | Optional labels |

- **Signals** are derived in code, never extracted: `corrected` (misconception set), `recurred` (more than one session). They are gap evidence and feed quiz priority.
- **Recurrence:** a concept seen again updates its note (`updates: <slug>`). The writer appends `session_ids` and `sources`, takes prose from the new payload, and keeps the note's misconception when the update has none. Tradeoffs between options live in ADRs, not notes. A slug is never overwritten.

### Importance grades

Importance only picks which notes get quizzed when notes outnumber question slots; structure comes from chapters.

| Dimension | Question | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| `usage` | What share of the project's entry points run through it? | None | One | More than one, under half | Half or more |
| `gap_cost` | What does it cost to recover once the gap shows? | Nothing | A local fix, found at once | A module reworked, or an undoable user-facing bug | Redesign, migration or irreversible damage |
| `centrality` | If AI writes the code, how much does an engineer need this to direct, review and debug it? | A footnote | A detail in a section | Opens a section | A chapter is built on it |

- **importance** = (`usage` + `centrality`) × `gap_cost`, 0–18: exposure × severity, computed in code so the formula can change without re-extraction. Notes with `usage` 0 are not quizzed. Example: "exclusive-create mode closes the check-then-write race" (2/3/3) scores 15; "normalize a slug again after truncating it" (2/1/0) scores 2.
- **Entry points** are commands a user, hook or skill can invoke, subcommands included (HTTP routes, jobs and pages elsewhere), plus the test suite.
- **Gap cost is one scale**, recovery cost. A crash seen on first run is usually 1; a wrong result a test catches, 2; silent wrong data, data loss or a security hole, 3. Detectability folds in: a silent failure spreads before anyone sees it.
- **Centrality is graded per category**, notes side by side, at most two 3s per category.
- **Reasons name the scenario first**, so disagreement shows as different scenarios. Boundary notes are graded three times and take the median.
- **Level** (ADR 0085): the engineer level expected to know the concept already (0 beginner, 1 mid, 2 senior; senior is the top). Notes and course sections are both graded; a section below the user's level starts unchecked in `course list`, never dropped. Sections are written once for every level, so changing level regenerates nothing.
- **Depth follows usage:** explain at the shallowest depth that explains behaviour the project hits.
- **Selection:** by section, in the order `.lc-course/docs/course/sections.txt` lists them, each line `<chapter>/<section> <level>` (ADR 0104).

### Grader evals

Model grades are checked by blind graders in `evals/`. Numbers per run in `evals/grader-runs/README.txt`. Agreement shows reliability only: graders share one model family and one set of anchors. The golden set (`evals/golden-set.json`) is 20 dev-ranked notes from three sessions; session `601fbf50` is the blind hold-out.

## 5. Quizzes

- **When:** once enough material builds up. A category is quiz-ready when it holds N notes not yet quizzed at or above an importance threshold (open question 12), counted in code.
- **Prompt:** a `SessionStart` hook prints one line, e.g. "5 new notes on *Database transactions*: quiz ready, run /learning-curve". `SessionEnd` cannot show output. `/clear` ends a session; `/compact` does not.
- **Format:** open-ended: key concepts, tradeoffs, project decisions, "what breaks if we switched to Y", "what would trigger replacing this".
- **Principle:** if the dev can't answer, they shouldn't continue; tech debt grows where understanding is missing.
- **Selection:** the reader's checked sections in `.lc-course/selection.json` (ADR 0104); code follows each section's `Notes:` links, drops passed notes and `usage` 0 notes, and groups the rest by section: notes by importance, sections by their top note; a note is eligible only in the first section that links it. The skill asks one question per section (3 per run), built from the section, all its notes and their cited code; it may combine notes but must test at least one eligible one.
- **Grading:** against the notes and ADRs plus a rubric, shown after answering, by the plugin subagent `agents/grader.md` with no tools and no CLAUDE.md, which sees only the material the question was built from, the question and the answer (ADR 0109). A right conclusion without the material's reason fails. A headless `claude -p` call was the first plan; it fires the installed plugin's `SessionEnd` hook on every run and adds a subprocess to test.
- **Records:** one append-only JSONL log per reader, `.lc-course/quiz.jsonl`, gitignored like `selection.json`: one line per graded answer (the note slugs it tests, question, answer, grade, reason, date, commit). A concept's state is derived from the log on read, never stored (ADR 0107). Answers stay on one machine; committing them would put one reader's wrong answers in a shared repo.

| Difficulty | Behavior |
|---|---|
| `learn` | Quiz offered, no consequence |
| `standard` | Quiz required. Fail → gap report; may continue. |
| `strict` | Must pass (e.g. ≥80%). Fail = hard stop, enforced by a `PreToolUse` hook on `Edit\|Write` reading `.lc-course/state.json`. |

Frequency: every chapter (default), every N chapters, or on demand.

## 6. Retest design

1. **Grade per concept.** Rubric items map to concept ids.
2. **Gap report:** what was missing (fundamental, tradeoff, rationale), with code lines and ADR links.
3. **Targeted remediation:** a section for failed concepts only.
4. **Retest** failed concepts only, with fresh questions from a new angle.
5. **Spaced review** at 1 / 3 / 7 / 21 days; shorter after a failure.
6. **Escape hatch** (even in strict): after N failures or an override, continue but log `knowledge-debt: <concepts>`, which resurfaces in the next quiz.

The gate is a commitment device for a solo dev, not anti-cheat.

## 7. Stack

No backend. The user's own Claude session is the model.

| Piece | Role |
|---|---|
| `skills/*/SKILL.md` | Prompts: extraction, code lessons, selection, decisions; later question generation and grading |
| `learning_curve/` + `schemas/` | Pydantic validation of model output and the writers, run through `uv run --project ${CLAUDE_PLUGIN_ROOT}` |
| `SessionEnd` hook | Copies the transcript and queues the session; no LLM call |
| `PreToolUse` hook (planned) | Strict-mode gate |
| Grader subagent | `agents/grader.md`: no tools, returns reason and verdict (ADR 0109) |
| State | `.lc-course/`, gitignored whole: config, staged payloads, transcripts, quiz log, and `docs/` with `decisions/`, `concepts/`, `course/` (ADR 0109) |
| Retrieval | None: the model reads whole digests (ADR 0031). Add search only when notes outgrow one request. |

Dev-only: eval harness for grader agreement (Cohen's kappa on ~30 hand-graded answers; below ~0.6 the strict gate is not trustworthy), run in GitHub Actions on prompt changes.

## 8. Dropped for now

Hosted tier: embeddings / vector DB, fine-tuning, XGBoost recall model, MCP server, Prometheus metrics. Local retrieval could ship inside a skill.

## 9. Risks

| Risk | Mitigation |
|---|---|
| Hallucinated decisions or lessons | Every claim cites a source, checked in code |
| Token cost on the user's plan | Prompt efficiency is a feature |
| Grading too lenient or strict | Grader-agreement eval (kappa ≥ ~0.6 before trusting strict) |
| Decisions made outside transcripts | `/decision` |
| Transcripts expire before capture (`cleanupPeriodDays`, default 30) | `course init` and the `SessionEnd` hook from project start |

## 10. Roadmap

Each phase is usable on its own.

### Phase 0 — Decision log and concept notes (done)

Shipped: `Decision` and `Concept` models, `validate`, `adr` and `notes` CLIs, the `SessionEnd` hook and queue, the transcript digest, the `learning-curve`, `decision` and `select` skills, and the plugin manifest. Live batches wrote this repo's ADRs and notes. Lessons that shaped the design:

- Format checks are not enough: the first spike cited 18 well-formed refs that pointed at nothing, so citations are checked against the digest.
- Per-note review does not scale (about 150 notes for 14 sessions), so the user confirms only decisions one by one and picks topics, never notes, at the end (ADR 0104).
- Chunking the digest is deferred: the largest is 65,627 chars. Split at exchange boundaries past about 100,000.

### Phase 1 — Code lessons, then chapters

**1a — Code lessons** (ADR 0072):

1. `code` source kind, pinned to a commit. Done.
2. Code-ref check: file exists at the commit, range fits (ADR 0091: `--session` optional, no `--code` flag). Done.
3. Code digest: `code tree`, then `code files` for the picked files; over 100,000 chars is rejected. Done.
4. `code-lessons` skill. Done.
5. Openings and `code refs`. Done.
6. **Live run + eval gate. Done.** First run kept 6 of 11 notes (5 were mechanics, now footnotes). The topic-first rerun (§1, §3, `doc` source kind) wrote all 9 outline chapters, 48 openings; a grader pass checked that each section teaches its concept before its notes, and its findings were fixed in every chapter. `code refs` passes on every opening. Findings fixed: an update keeps the note's misconception when it brings none (`alternatives` dropped); the `learning-curve` entry-point list is checked against the CLIs by a test. Still open: an update overwrites the explanation and rubric by design; code-lessons counts entry points from the tree per run, so its "N of M" can differ between runs.
7. **Drift review on code change.** Done. `code drift` lists notes whose cited file changed since the ref's commit, with the diff (renames followed); `/drift` rules each unchanged (re-cite at `HEAD`, renamed names updated), changed (edit only the sentences made false, via `updates`) or gone (flag for the dev). A drift update sets `replace_code`, so its code refs replace all the note's old ones; a harvest update replaces only old refs into files it re-cites (ADR 0106). Eval: on this repo's 6 code notes, 5 unchanged and 1 changed; in a throwaway clone with a rename, a fail-fast change and a deleted `--rev` resolution, a headless run got all 6 verdicts right. Its first run re-cited a moved test by shifting line numbers and landed on the neighbouring test, which still passed the ref check; the skill now locates blocks by content and review shows each ref's first line.

**1b — Concept harvest** (ADR 0101). Code and its history are read together, by area, never commit by commit. The output is concept notes, pooled and deduplicated, then ranked; the kept notes are grouped into topic chapters.

1. **Evidence.** Code is the default anchor: a note cites the lines that show the concept. Transcripts, commits, ADRs and docs support it. The model also weighs concepts no line shows but the code depends on (a framework's internals, why one technology over its alternatives); such a note cites a non-code anchor (a doc, an ADR, a manifest entry) and is taught as context. A concept the code touches indirectly (a list's `key` prop for reconciliation) cites that code.
2. **Holistic mode.** The whole codebase at `HEAD` with its git history, for an established codebase or mid-project adoption. Old transcripts only with an option. One subagent per area reads that area's code (`code files`) and its history (`code history`) and stages candidate notes; the main agent pools, merges and ranks them (ADR 0103). History is every commit message at full depth, nothing filtered, paged at commit boundaries under the 100,000-char digest cap; the subagent pulls a diff (`git show <sha> -- <path>`) only where a message hints at a reason. Each subagent gets the existing notes' titles and categories and marks a candidate that teaches the same concept as `updates: <slug>`; the main agent merges duplicates across areas and settles two areas pointing one concept at different notes. Process: `skills/code-lessons/SKILL.md`.
3. **Incremental mode.** After v1. The sessions and commits since the last harvest. After each session's batch, the model judges whether that work holds a concept vital to the codebase that no chapter teaches yet; if so, the plugin asks whether to harvest. No fixed count decides it, and a chapter has no minimum size: a short chapter is fine if its concepts are vital. A manual run first says whether enough material exists. Never one session at a time.
4. **`revisited` links.** After v1. A refactor that reverses an earlier decision links on the original ADR.
5. **Eval.** A holistic run on this repo, compared with the 9 hand-reviewed chapters. First run (2026-12-22, at `a8e1672`, 7 areas, about 688k subagent tokens): 67 candidates (34 updates, 33 new), all passing `notes --check`; 7 duplicate groups across areas and 4 footnotes left about 55. It surfaced a Git chapter the hand course lacks and pipeline design as the largest topic. It lost the Building Python CLIs chapter and thinned Python tooling, because subagents skipped concepts existing notes covered; no note reached centrality 3, since no subagent sees other areas; the skill wrote `--rev` after the subcommand; one subagent's search printed a line of `docs/course/`. The skill now keeps covered concepts as `updates`, regrades centrality over the pool, puts `--rev` first and bars `docs/course/` and `docs/concepts/` bodies. Rerun of 3 areas (code-digest, sessions, models) at `d68e155`: 45 candidates, up from 29; the exit-codes note came back and the first centrality 3 appeared. Two subagents still dropped 18 covered concepts (`main(argv)`, flag vs subcommand among them) to fit a 15-line reply that listed one line per note; the reply now carries only the staged path, the check result and decision candidates. Rerun of code-digest and models at `c7f2a29` with the short reply: 19 and 50 candidates, nothing dropped; Building CLIs is back (about 8 concepts: exit codes, `main(argv)`, flag vs subcommand, collected errors, dry run, stdin, argparse; not `python -m` or stdout vs stderr). 45 of the 50 were updates, and an update replaces a note's text, so a harvest reworded lessons that had not changed; harvest updates now copy the existing text and only re-cite, unless the code contradicts it. Full run at `6c3f50b` (about 934k subagent tokens): 180 candidates, 43 new and 137 updates; 118 of the updates repeated the note's text word for word and 19 changed it. The user's note review stopped after 4 categories in favour of picking topics (ADR 0104), and the merge was written at `629649c`, after an update stopped dropping old code refs into files it does not re-cite (ADR 0106). Each course section's In this repo part ends with links to its notes (`04d0ed4`).

### Later phases

v1 is Phase 2, then Phase 5. Phases 3 and 4 follow v1. Phase numbers stay as they are.

**Phase 2 steps:** (1) `Answer` model and `quiz` CLI: `quiz record` validates and appends, `quiz status` derives each note's state. (2) Question pick in code from `selection.json` (§5 Selection). (3) `/quiz` skill, `learn` mode, subagent grader. (4) Eval: about 30 hand-graded answers, pass bar set before the run, one run and one fix pass. Done: kappa 0.90 after one fix, no false pass (`evals/quiz-runs/README.txt`); the shipped agent still needs one run with the plugin loaded. Deferred past v1: quiz readiness (question 12; the reader runs `/quiz`), the `SessionStart` prompt, quiz config (question 10).

**Phase 5 steps:** (1) Zensical builds `.lc-course/docs/` from `.lc-course/mkdocs.yml`; the `/site` skill runs it as `uvx zensical==<pin> serve` on 127.0.0.1, so the project never lists it as a dependency and the user installs nothing beyond uv. (2) `course site` writes the config: a `nav:` in `sections.txt` order with the sections left out of `selection.json` omitted, so the site and `/quiz` read one selection; changing it is `course check`/`uncheck`, then `course site` again. It also copies the theme (CSS and JS shipped in `learning_curve/site/`) into `.lc-course/docs/`, names the site after the project folder, and writes a root `index.html` that redirects to the first page: there is no home page. (3) Light/dark toggle from `theme.palette`. A font-size control kept in `localStorage` shipped, then was removed in the restyle: browser zoom already does it. (4) An ADR table page, last in the nav. The footer credits the plugin, never the reader. No level or selection controls on the site: a static page cannot write `.lc-course/`; a dynamic page waits for the quiz API below.

**Also after v1:** a local server (`course site --serve`, bound to `127.0.0.1`) so the site can change the level and the section selection through the same code as the CLI, then rebuild; on the same server, a quiz API: the page posts an answer, the server grades it with the `/quiz` grader's inputs and streams the feedback back over server-sent events, recording through `quiz record` (open: `claude -p` or the Anthropic API, FastAPI or the standard library; the server must reject requests whose `Host`/`Origin` is not `127.0.0.1`); 1b incremental mode and `revisited` links; two `code-lessons` gaps (a harvest update copies the rubric, so `usage` goes stale: regrade it; when several areas rewrite one note, the main agent picks one wording); about 11 decision candidates from Phase 1 commits, recorded only if they shape code and are hard to reverse.

| Phase | Scope | Eval gate |
|---|---|---|
| 2 — Quizzes (`learn`), v1 | Question generation, subagent grader, per-concept rubric | Grader agreement on ~30 hand-graded answers |
| 5 — HTML site, v1 | Static site from the Markdown course | — |
| 3 — Enforcement, after v1 | `standard` + `strict`, `PreToolUse` gate, gap report, retest, escape hatch | Strict ships only if kappa ≥ ~0.6 |
| 4 — Spaced review, after v1 | Scheduler, frequency config | — |

## 11. Open questions

1. **Pass threshold for `standard`.** Does it use one to trigger the gap report?
2. **Escape-hatch N.** How many failures before it opens? Configurable?
3. **Retest intervals after failure.** Exact schedule?
4. **ADR status transitions.** Who moves `provisional` → `accepted`, and sets `upgrade_trigger` for inferred ADRs?
5. **Quiz records.** Resolved: `.lc-course/quiz.jsonl`, state derived on read (§5 Records).
6. **HTML site.** What triggers moving from Markdown?
7. **Important fixes.** What makes a fix or enhancement worth a quiz, and where does it go?
8. **Draining trigger.** Nothing prompts the user to run the review. Candidate: a `SessionStart` line, "N sessions staged — run /learning-curve".
9. **Notes per session.** No cap yet. Set one at about twice the highest legitimate count once enough sessions are measured.
10. **Quiz config.** Question count and pass thresholds per concept, chapter and quiz.
11. **Review log.** Store each confirm, edit or reject from review (e.g. `.lc-course/reviews.jsonl`) as eval data for the prompts.
12. **Quiz readiness N.** How many notes at what importance make a category worth a quiz?
13. **Doc citations.** How much of a general lesson needs a citation, and how is an uncited claim caught?
