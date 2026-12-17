---
name: code-lessons
description: Outline a repo's committed code into chapters of high-level concepts, write each chapter's and section's opening, then the concept notes that support them, for code written without a recorded session (finished projects, code started before the plugin, code the AI wrote unprompted). Use when the user asks to build or extend the course from the code itself.
disable-model-invocation: true
allowed-tools: Bash(uv run *), Bash(git status *), Bash(git log *)
---

# Code lessons

Read the repo at one commit and teach the high-level concepts a developer needs to understand and rebuild it: how the data flows, how the models are designed, how the plugin or app is put together, what each module owns and how to decide where code belongs, how the tests work, and the decisions (ADRs) that shape it. The course core is an outline of chapters, one concept each, with openings that walk through the code (DESIGN §1 "Core is high-level concepts", §3). Concept notes come after, only where a chapter needs one. Fine mechanics (a tool gotcha, a library idiom, a bug a test catches) are footnotes under the section they serve, not notes.

Code shows what was built, not what the developer got wrong or why they chose it: never invent a mistake or a rationale the code, commit messages, ADRs and DESIGN.md do not show.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## 1. Commit first

The digest reads committed code only, so uncommitted edits are invisible and cannot be cited. Run `git status --porcelain`. If it prints anything, tell the user which files are uncommitted and ask them to commit (or stash) and rerun. Stop.

## 2. Gather context

1. Run `code tree`. It lists every tracked path at `HEAD`.
2. List existing concept note slugs (`docs/concepts/*.md`, the filename without `.md`), the `category:` line of each, ADR titles (`docs/decisions/*.md`), and existing openings (`docs/course/*/`). You need them to avoid duplicates and to reuse names.
3. Pick the key files from the tree: the entry points (commands, routes, jobs, pages, hooks, whatever this project's users and tools invoke), the modules they run through, the models, the test suite, and the build and plugin config. Skip generated, vendored and lock files. The tree is the whole input for this choice; do not assume a language or framework.
4. Run `code files <path>...` for the key files. Over 100,000 chars is rejected: ask for fewer files per call, and group calls by module.
5. Read DESIGN.md (or the README) if the repo has one, and run `git log --format='%h %s%n%b' -- <path>` for a key file, to find stated reasons.

Every printed file starts with a `<sha>:<path>` header, and every line with `L<n> `. Use the same `<sha>` for every citation in this run.

## 3. Outline

Propose the chapters, in reading order, each one high-level concept a developer needs to understand and rebuild this codebase. A feature is one kind of chapter; most are not. Look for:

- **Data flow:** the path data takes from its entry point to where it is stored and read back, across every module, and where along that path each validation runs (and what gets through if a step is bypassed).
- **Framework anatomy:** how the project plugs into its platform (a plugin's manifest and hooks, an app's routes and config), and why it is built that way.
- **Model design:** the data models, the trust boundary, what is validated and what is left alone.
- **Module responsibilities:** what each module owns, which way imports run, and how to decide where new code belongs.
- **Cross-cutting techniques** the code relies on everywhere (checking citations, writing files safely, error handling).
- **The test suite:** what the tests pin and how they build fixtures.
- **Tech stack:** the tools and the gate that runs them.
- **Features** whose ADRs weighed alternatives.

For each chapter give: a slug (lowercase words joined by `-`), one line on the concept, its sections (one topic each, with a slug), the ADRs it cites, and the key files it spans. DESIGN §3 "Example outline" shows this repo's outline. Show the outline to the user; they rename, merge, reorder or drop chapters and sections. Chapter detection is not built yet, so the user's outline stands.

## 4. Openings

Teach before quizzing (DESIGN §3 "Openings"): a chapter opens with the why, each section with the how. Write them from the digest already read in step 2 and the ADRs. Do not rerun `code files` unless a section needs a file not yet read.

1. **Reader level.** Read `level` from `.course/config.json` (0 beginner, 1 mid, 2 senior, 3 staff+; missing means 1). Explain only what a reader at that level would not already know; do not explain the language or the stack's basics to a senior.
2. **Chapter opening**, `docs/course/<chapter>/chapter.md`: the concept and why a developer needs it, described as what it is made of (for a plugin: manifest, skills, hooks, the code they call), each part with its code and the decisions that shape it (for each relevant ADR: the problem, the options weighed, the choice, linked as `docs/decisions/NNNN-slug.md`). Place each ADR under the part it shaped. Then the code it spans, one line per module, in the order the sections teach them.
3. **Section opening**, `docs/course/<chapter>/<section>.md`, one per section: a map of the code the topic spans (each function, class or file and its job, one line each), then one traced flow through it, from the entry point a user or tool invokes to its result, step by step.
4. **Scope.** An opening covers the code its concept spans, the whole codebase when the concept does (the data flow, which module owns what), and leads into its concepts. It is not a file-by-file dump: name a file only for its part in the concept.
5. **Footnotes.** End a section opening with a `## Footnotes` list for mechanics that serve its topic, one line each with a ref: a bug a test or the first run catches and that teaches no idea that carries over, a tool gotcha the code already handles, a language or library idiom. These are never concept notes.
6. **Cite.** Cite `<sha>:<path>:L<n>` or `L<n>-<m>` wherever pointing at the line helps the reader follow the code. To show an invalid ref as an example, name its parts separately (the file, the commit, the line); written whole, `code refs` rejects it. Rationale is a reason a commit, ADR or DESIGN.md states, or a property the cited code shows.
7. **Check.** Run `code refs <file>...` on every opening. On errors, fix the ref from the digest and rerun; stop on exit 1 and never leave a failing ref on disk.
8. **Review.** Show the user each opening. They judge whether it teaches the concept before its notes; revise and rerun `code refs` after every change.

## 5. Supporting notes

Extract a concept note only where a section needs one: a concept its opening leads into that a developer at the reader's level would miss or get wrong, and that carries to other code. Anything step 4's footnote rule covers stays a footnote. Extract concept notes only; a decision needs alternatives weighed, which code does not show: leave ADRs to `/decision` and `/learning-curve`.

Follow the concept note rules, rubric and examples in `${CLAUDE_PLUGIN_ROOT}/skills/learning-curve/SKILL.md` §3 "Concept notes" and "Rubric" (read that section now), with these differences:

- **Citations.** Cite code as `{"kind": "code", "ref": "<sha>:<path>:L<n>"}` or `L<n>-<m>`, using the header's `<sha>` and path and the `L<n>` markers. A range has one `L`. A commit message that states the reason for the code is a second source, `{"kind": "commit", "ref": "<short sha>"}`.
- **`session_ids`** is `[]`. There is no session.
- **No `misconception`.** Code never shows the developer's mistake.
- **Rationale from evidence, not intent.** Write `why_it_came_up` as what the code needs the concept for. Look for a stated reason in commit messages, ADRs and DESIGN.md first. Without one, ground the reason in what the code shows and cite it: an import a module avoids, a fake a test passes in, a caller that depends on it. Never state an intent ("chosen because...") or `alternatives` that no commit, ADR or DESIGN.md states.
- **`usage`** counts this repo's entry points, which you listed from the tree in step 2, plus the test suite. State the count in the reason, as in "2 of 9".
- **Recurrence:** a concept that matches an existing note slug gets `updates: <slug>`, keeping its `category` and `part`.

Write all notes as one JSON list to `.course/staged/code-<sha>-concepts.json`, then run `notes --check <file>` without `--session`. On errors, fix the payload from the digest and rerun. If a note cannot pass without inventing something, drop it and tell the user why.

## 6. Review and write notes

1. Review as in `/learning-curve` §5 step 2: one row per category (name, note count, new or existing, two or three example titles), plus the section each note supports. The user can rename, merge or drop categories, or open one to edit or drop single notes. A category that already has notes on disk cannot be renamed or merged away. For each note the user opens, show its cited lines, so they can judge whether the lesson is real or the rationale invented. Rerun `notes --check` after every change. Write nothing before the user is done.
2. Rerun `notes --check <file>`. For an `already exists` conflict, set that note's `updates` to the existing slug and rerun.
3. Run `notes <file>` once. It writes all notes or none. If the write fails, show the error and stop.
4. End each section opening's map with the notes it leads into (`docs/concepts/<slug>.md`), above its footnotes, and rerun `code refs` on the changed openings.

End with a summary: the commit read, the outline, the openings written, notes written per chapter, and what the user dropped.
