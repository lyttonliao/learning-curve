---
name: code-lessons
description: Extract concept notes and write chapter and section openings from a repo's committed code, for code written without a recorded session (finished projects, code started before the plugin, code the AI wrote unprompted). Use when the user asks to build or extend the course from the code itself.
disable-model-invocation: true
allowed-tools: Bash(uv run *), Bash(git status *), Bash(git log *)
---

# Code lessons

Read the repo at one commit and turn the code into concept notes for the course, then review them with the user and write them. Code shows what was built, not what the developer got wrong or why they chose it, so these notes are weaker than notes from a session: never invent a mistake or a rationale the code and commit messages do not show.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## 1. Commit first

The digest reads committed code only, so uncommitted edits are invisible and cannot be cited. Run `git status --porcelain`. If it prints anything, tell the user which files are uncommitted and ask them to commit (or stash) and rerun. Stop.

## 2. Gather context

1. Run `code tree`. It lists every tracked path at `HEAD`.
2. List existing concept note slugs (`docs/concepts/*.md`, the filename without `.md`), the `category:` line of each, and ADR titles (`docs/decisions/*.md`). You need them to avoid duplicates and to reuse categories.
3. Pick the key files from the tree: the entry points (commands, routes, jobs, pages, hooks, whatever this project's users and tools invoke), the modules they run through, and the test suite. Skip generated, vendored and lock files. The tree is the whole input for this choice; do not assume a language or framework.
4. Run `code files <path>...` for the key files. Over 100,000 chars is rejected: ask for fewer files per call, and group calls by module.
5. Optionally run `git log --format='%h %s%n%b' -- <path>` for a key file, to find commit messages that state a reason.

Every printed file starts with a `<sha>:<path>` header, and every line with `L<n> `. Use the same `<sha>` for every citation in this run.

## 3. Extract notes

Extract concept notes only. A decision needs alternatives weighed, which code does not show: leave ADRs to `/decision` and `/learning-curve`.

Follow the concept note rules, rubric and examples in `${CLAUDE_PLUGIN_ROOT}/skills/learning-curve/SKILL.md` §3 "Concept notes" and "Rubric" (read that section now), with these differences:

- **Citations.** Cite code as `{"kind": "code", "ref": "<sha>:<path>:L<n>"}` or `L<n>-<m>`, using the header's `<sha>` and path and the `L<n>` markers. A range has one `L`. A commit message that states the reason for the code is a second source, `{"kind": "commit", "ref": "<short sha>"}`.
- **`session_ids`** is `[]`. There is no session.
- **No `misconception`.** Code never shows the developer's mistake.
- **Rationale from evidence, not intent.** Write `why_it_came_up` as what the code needs the concept for. Look for a stated reason in commit messages, ADRs and DESIGN.md first. Without one, ground the reason in what the code shows and cite it: an import a module avoids, a fake a test passes in, a caller that depends on it. Never state an intent ("chosen because...") or `alternatives` that no commit, ADR or DESIGN.md states.
- **`usage`** counts this repo's entry points, which you listed from the tree in step 2, plus the test suite. State the count in the reason, as in "2 of 9".
- **Recurrence:** a concept that matches an existing note slug gets `updates: <slug>`, keeping its `category` and `part`.

## 4. Check before review

Write all notes as one JSON list to `.course/staged/code-<sha>-concepts.json`, then run `notes --check <file>` without `--session`. On errors, fix the payload from the digest and rerun. If a note cannot pass without inventing something, drop it and tell the user why.

## 5. Review with the user

Same as `/learning-curve` §5 step 2: one row per category (name, note count, new or existing, two or three example titles). The user can rename, merge or drop categories, or open one to edit or drop single notes. A category that already has notes on disk cannot be renamed or merged away. For each note the user opens, show its cited lines, so they can judge whether the lesson is real or the rationale invented. Rerun `notes --check` after every change. Write nothing before the user is done.

## 6. Write

1. Rerun `notes --check <file>`. For an `already exists` conflict, set that note's `updates` to the existing slug and rerun.
2. Run `notes <file>` once. It writes all notes or none.
3. If the write fails, show the error and stop.

## 7. Openings

Teach before quizzing (DESIGN §3 "Openings"): a chapter opens with the why, each section with the how, before its concepts and quiz. Write them from the digest already read in step 2, the ADRs, and the notes just written. Do not rerun `code files` unless a section needs a file not yet read.

1. **Name the chapter and its sections.** Propose a chapter slug (the feature) and one section slug per key module it touches, and let the user rename, merge or drop them. Slugs are lowercase words joined by `-`. Chapter detection is not built yet, so the user's names stand.
2. **Reader level.** Read `level` from `.course/config.json` (0 beginner, 1 mid, 2 senior, 3 staff+; missing means 1). Explain only what a reader at that level would not already know; do not explain the language or the stack's basics to a senior.
3. **Chapter opening**, `docs/course/<chapter>/chapter.md`: what the feature does for its user, the decisions it made (for each relevant ADR: the problem, the options weighed, the choice, linked as `docs/decisions/NNNN-slug.md`), and which modules it touches, one line each, in the order the sections teach them.
4. **Section opening**, `docs/course/<chapter>/<section>.md`, one per section: a map of the module (each function or class and its job, one line each), then one traced flow through it, from the entry point a user or tool invokes to its result, step by step. End by naming the concept notes the section leads into (`docs/concepts/<slug>.md`).
5. **Cite and stay in scope.** Cite `<sha>:<path>:L<n>` or `L<n>-<m>` wherever pointing at the line helps the reader follow the code, with the same `<sha>` as the notes. To show an invalid ref as an example, name its parts separately (the file, the commit, the line); written whole, `code refs` rejects it. Cover only code the chapter or section teaches: an opening is not a whole-repo explainer. Rationale follows step 3's rule: a reason a commit, ADR or DESIGN.md states, or a property the cited code shows.
6. **Check.** Run `code refs <file>...` on every opening. On errors, fix the ref from the digest and rerun; stop on exit 1 and never leave a failing ref on disk.
7. **Review.** Show the user each opening. They judge whether it teaches the code before its concepts; revise and rerun `code refs` after every change.

End with a summary: the commit read, notes written per category, the categories and notes the user dropped, and the openings written.
