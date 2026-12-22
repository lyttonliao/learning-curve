---
name: code-lessons
description: Outline the topics a repo's code relies on into chapters of concepts, teach each concept in general from cited docs, then show how the repo implements it, for code written without a recorded session (finished projects, code started before the plugin, code the AI wrote unprompted). Use when the user asks to build or extend the course from the code itself.
disable-model-invocation: true
allowed-tools: Bash(uv run *), Bash(git status *), Bash(git log *), WebFetch, WebSearch
---

# Code lessons

Read the repo at one commit, find the domains and technologies it relies on, and teach each one as a chapter (ADR 0095, DESIGN §3 "Chapters and sections"). A chapter is one topic (Pydantic, safe file writes, Claude Code plugins); its sections are the concepts an engineer needs under that topic. Each section teaches its concept in general first, from cited sources, then shows **In this repo**: the code that implements it and the ADRs that shaped it. A capstone chapter comes last: how the app fits together, its data flow, which module owns what, and where new code belongs. Concept notes come after, only where a section needs one. Fine mechanics (a tool gotcha, a library idiom, a bug a test catches) are footnotes under the section they serve, not notes.

Code shows what was built, not what the developer got wrong or why they chose it: never invent a mistake or a rationale the code, commit messages, ADRs and DESIGN.md do not show. The same holds for docs: state only what a cited page says.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## 1. Commit first

The digest reads committed code only, so uncommitted edits are invisible and cannot be cited. Run `git status --porcelain`. If it prints anything, tell the user which files are uncommitted and ask them to commit (or stash) and rerun. Stop.

## 2. Gather context

1. Run `code tree`. It lists every tracked path at `HEAD`.
2. List existing concept note slugs (`docs/concepts/*.md`, the filename without `.md`), the `category:` line of each, ADR titles (`docs/decisions/*.md`), and existing openings (`docs/course/*/`). You need them to avoid duplicates and to reuse names.
3. Pick the key files from the tree: the entry points (commands, routes, jobs, pages, hooks, whatever this project's users and tools invoke), the modules they run through, the models, the test suite, and the build and platform config. Skip generated, vendored and lock files. The tree is the whole input for this choice; do not assume a language or framework.
4. Run `code files <path>...` for the key files. Over 100,000 chars is rejected: ask for fewer files per call, and group calls by module.
5. Find the topics the code relies on: declared dependencies (`pyproject.toml`, `package.json`, `go.mod`, or this stack's equivalent), the imports in the files read, the platform config (a plugin manifest such as `plugin.json`, a framework's config), and the techniques the code repeats across modules (writing files safely, validating model output). A dependency the code barely touches is not a topic.
6. Read DESIGN.md (or the README) if the repo has one, and run `git log --format='%h %s%n%b' -- <path>` for a key file, to find stated reasons.

Every printed file starts with a `<sha>:<path>` header, and every line with `L<n> `. Use the same `<sha>` for every citation in this run.

## 3. Outline

Propose the chapters in reading order, one topic each, so that a later chapter can build on an earlier one's concepts. For each chapter, list the concepts an engineer needs under that topic, not only the ones this repo uses: a plugin chapter covers subagents and MCP servers even if the repo ships neither. Mark each concept as **used** (the repo has code for it; taught deep, with an In this repo part) or **context** (taught briefly, no In this repo part). End with the capstone chapter: the data flow from entry point to storage, module responsibilities and which way imports run, and how to decide where new code belongs.

For each chapter give: a slug (lowercase words joined by `-`), one line on the topic, its sections (one concept each, with a slug and used or context), the ADRs it cites, and the key files it spans. DESIGN §3 "Chapters and sections" shows this repo's outline. Show the outline to the user; they rename, merge, reorder or drop chapters and sections. The user's outline stands.

## 4. Research

For each section, find what the concept is from sources outside the repo before writing about it.

1. **Source order.** Official docs for the technology first (the library's, the platform's, the language's). Where none cover the concept, credible educational material: a textbook, course notes, a well-known reference. Never a forum answer or an unattributed blog post.
2. **Fetch, then cite.** Use `WebSearch` to find the page and `WebFetch` to read it. Cite only a page you fetched in this run, and only for what it says.
3. **Record** each source as a URL with the `#fragment` of the cited section and today's date as `accessed` (ADR 0096). Take the fragment from the heading's `id` in the page's HTML (`curl -s <url> | grep -o 'id="[^"]*"'`), never from the heading text: `WebFetch` returns Markdown without ids, and a guessed fragment passes the format check but lands at the top of the page. A page without section anchors cannot be cited this way; find another page or tell the user.
4. **Quote only what you read.** `WebFetch` summarizes the part of a long page it did not return verbatim. Re-fetch that part before quoting or citing a claim from it.
5. **Versions.** Where the repo pins a version, read the docs for that version, or say in the section that the docs describe a newer one.

Research one chapter at a time, just before its openings, not the whole outline up front.

## 5. Openings

Teach before quizzing (DESIGN §3 "Openings"): a chapter opens with the why, each section with the concept and how the repo uses it. Write them from the digest already read in step 2, the ADRs and the sources from step 4. Do not rerun `code files` unless a section needs a file not yet read.

1. **Reader level.** Read `level` from `.course/config.json` (0 beginner, 1 mid, 2 senior, 3 staff+; missing means 1). Explain only what a reader at that level would not already know; do not explain the language or the stack's basics to a senior.
2. **Chapter opening**, `docs/course/<chapter>/chapter.md`: the topic and why an engineer working on this repo needs it, what the topic is made of, and the sections in reading order, marking which ones the repo uses.
3. **Section opening**, `docs/course/<chapter>/<section>.md`, one per section:
   1. **The concept**, in general, from the step 4 sources: what it is, the problem it solves, how it behaves, one concrete example. Cite the source inline where a claim comes from it.
   2. **In this repo**, for a used concept only: a map of the code that implements it (each function, class or file and its job, one line each), then one traced flow through it, from the entry point a user or tool invokes to its result, step by step. Place each ADR under the part of the code it shaped: the problem, the options weighed, the choice, linked as `docs/decisions/NNNN-slug.md`.
   3. **`## Footnotes`**, if any: mechanics that serve the concept, one line each with a ref: a bug a test or the first run catches and that teaches no idea that carries over, a tool gotcha the code already handles, a language or library idiom. These are never concept notes.
   4. **`## Sources`**, last: one line per cited page, as `[Page title § Section](https://…#section), accessed YYYY-MM-DD`.
4. **Scope.** The capstone's openings cover the whole codebase; other openings cover only the code their concept spans. An opening is not a file-by-file dump: name a file only for its part in the concept.
5. **Cite code.** Cite `<sha>:<path>:L<n>` or `L<n>-<m>` wherever pointing at the line helps the reader follow the code. To show an invalid ref as an example, name its parts separately (the file, the commit, the line); written whole, `code refs` rejects it. Rationale is a reason a commit, ADR or DESIGN.md states, or a property the cited code shows.
6. **Check.** Run `code refs <file>...` on every opening. It checks code refs only; the Sources list is not checked. On errors, fix the ref from the digest and rerun; stop on exit 1 and never leave a failing ref on disk.
7. **Review.** Show the user each opening. They judge whether it teaches the concept before its notes; revise and rerun `code refs` after every change.

## 6. Supporting notes

Extract a concept note only where a section needs one: a concept its opening leads into that a developer at the reader's level would miss or get wrong, and that carries to other code. Anything step 5's footnote rule covers stays a footnote. Extract concept notes only; a decision needs alternatives weighed, which code does not show: leave ADRs to `/decision` and `/learning-curve`.

Follow the concept note rules, rubric and examples in `${CLAUDE_PLUGIN_ROOT}/skills/learning-curve/SKILL.md` §3 "Concept notes" and "Rubric" (read that section now), with these differences:

- **Citations.** Cite code as `{"kind": "code", "ref": "<sha>:<path>:L<n>"}` or `L<n>-<m>`, using the header's `<sha>` and path and the `L<n>` markers. A range has one `L`. A commit message that states the reason for the code is a second source, `{"kind": "commit", "ref": "<short sha>"}`. A step 4 page is `{"kind": "doc", "ref": "https://…#section", "accessed": "YYYY-MM-DD"}`. Every note still needs a code source: a doc says what the concept is, not that this repo uses it.
- **`session_ids`** is `[]`. There is no session.
- **No `misconception`.** Code never shows the developer's mistake.
- **Rationale from evidence, not intent.** Write `why_it_came_up` as what the code needs the concept for. Look for a stated reason in commit messages, ADRs and DESIGN.md first. Without one, ground the reason in what the code shows and cite it: an import a module avoids, a fake a test passes in, a caller that depends on it. Never state an intent ("chosen because...") or `alternatives` that no commit, ADR or DESIGN.md states.
- **`usage`** counts this repo's entry points, which you listed from the tree in step 2, plus the test suite. State the count in the reason, as in "2 of 9".
- **Recurrence:** a concept that matches an existing note slug gets `updates: <slug>`, keeping its `category` and `part`.

Write all notes as one JSON list to `.course/staged/code-<sha>-concepts.json`, then run `notes --check <file>` without `--session`. On errors, fix the payload from the digest and rerun. If a note cannot pass without inventing something, drop it and tell the user why.

## 7. Review and write notes

1. Review as in `/learning-curve` §5 step 2: one row per category (name, note count, new or existing, two or three example titles), plus the section each note supports. The user can rename, merge or drop categories, or open one to edit or drop single notes. A category that already has notes on disk cannot be renamed or merged away. For each note the user opens, show its cited lines, so they can judge whether the lesson is real or the rationale invented. Rerun `notes --check` after every change. Write nothing before the user is done.
2. Rerun `notes --check <file>`. For an `already exists` conflict, set that note's `updates` to the existing slug and rerun.
3. Run `notes <file>` once. It writes all notes or none. If the write fails, show the error and stop.
4. Add the notes each section leads into (`docs/concepts/<slug>.md`) at the end of its In this repo part, above its footnotes, and rerun `code refs` on the changed openings.

End with a summary: the commit read, the outline, the sources cited per chapter, the openings written, notes written per chapter, and what the user dropped.

## Regenerate a chapter

When the user asks to regenerate a chapter after the code changed, redo only that chapter:

1. Step 1 (commit first) still applies.
2. Rerun step 2 for the chapter's key files only, at `HEAD`.
3. Skip steps 3 and 4: keep the chapter's sections and reuse each opening's `## Sources`. Research again only if the user asks or a section now needs a page it does not cite.
4. Rewrite its openings as in step 5, keeping the links to supporting notes, then run its check and review. A rewrite replaces any edits the user made to those files: say so before writing.
