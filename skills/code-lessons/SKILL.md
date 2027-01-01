---
name: code-lessons
description: Harvest the concepts a repo's code relies on, area by area with one subagent each, reading the code with its full commit history; pool and rank the notes, group the kept ones into topic chapters, teach each concept in general from cited docs, then show how the repo implements it. For code written without a recorded session (established codebases, code started before the plugin, code the AI wrote unprompted). Use when the user asks to build or extend the course from the code itself.
disable-model-invocation: true
allowed-tools: Bash(uv run *), Bash(git status *), Bash(git log -1 *), Bash(git show *), Agent, WebFetch, WebSearch
---

# Code lessons

Holistic mode of the concept harvest: read the whole repo at one commit with its history, harvest concept notes area by area, then decide what to teach. The code chooses the topics; it does not shape how they are taught. A chapter is one topic, a domain or technology the code relies on (a web framework, data validation, writing files safely, a cloud platform), taught as that topic: what an engineer needs to know about it in any project, in the order a good textbook would teach it. Its sections are the concepts that topic needs, whether or not the repo uses each one. Each section teaches its concept in general first, from cited sources, so a reader could apply it in another codebase; then **In this repo** supplements it: the code that implements it and the ADRs that shaped it. The repo's code is an example of the concept, never its definition. The test of a section is that its reader can then write the thing in this repo (a migration, a query, a policy), without opening the docs or the cited files: it picks out of the docs what matters, and shows the code instead of pointing at it. A capstone chapter comes last: how the app fits together, its data flow, which module owns what, and where new code belongs. Fine mechanics (a tool gotcha, a library idiom, a bug a test catches) are footnotes under the section they serve, not notes.

Code shows what was built, not what the developer got wrong or why they chose it: never invent a mistake or a rationale the code, commit messages and the project's design docs do not show. The same holds for docs: state only what a cited page says.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## Asking the user

Every choice in this skill goes to the user through `AskUserQuestion`, never as a question at the end of a reply: do the reasoning first, so the user only picks. Put the recommended option first, with `(Recommended)` in its label. Each question must read on its own, since the dialog can hide the reply above it: name the chapter, area, note or decision it is about. Limits: at most 4 questions a call and 2 to 4 options a question; the dialog adds `Other` for free text, so never add an option for it. An answer only the user can author (an ADR's fields) is asked in a reply instead. End the skill with one line naming the next command to type, such as `/learning-curve:select`, and why.

## Model

Steps 6 to 8 (outline, research, openings) need the strongest model available. If this session runs on a Sonnet or Haiku model, ask before step 1: **Switch (Recommended)**, which stops so the user runs `/model opus` and reruns this skill, or **Go on**. A smaller model wrote sections of about 200 words, most with no example.

## 0. Extend or rebuild

If `.lc-course/docs/concepts/` holds no notes, skip to step 1. Otherwise ask with `AskUserQuestion`:

- **Extend (Recommended):** keep the course. New concepts become notes; a concept an existing note covers keeps its text and gets fresh code refs (step 3.5).
- **Rebuild:** write the course again from scratch, for example after a run on a weaker model. Extend never rewrites a lesson whose code is unchanged, so only a rebuild replaces weak text.

On Rebuild, move `.lc-course/docs/concepts/` and `.lc-course/docs/course/` into `.lc-course/old/<YYYYMMDD-HHMM>/`, never delete them, and tell the user where they went. Leave `.lc-course/docs/decisions/`: ADRs come from `/decision` and `/learning-curve`, not from this skill.

## 1. Commit first

The digest reads committed code only, so uncommitted edits are invisible and cannot be cited. Run `git status --porcelain`. Plugin output is never the user's to commit: everything the plugin writes belongs under `.lc-course/`, which ignores itself. If the list holds a path the plugin wrote elsewhere (a `.course/` from plugin 0.2.0 or earlier, a `.cache/` from Zensical), append it to `.git/info/exclude`, which ignores it in this clone without editing the project's `.gitignore`; tell the user which paths, and leave them out of the list. If anything else remains, tell the user which files are uncommitted and ask them to commit (or stash) and rerun. Stop.

## 2. Areas

1. Run `code tree`. It lists every tracked path at `HEAD`. Note `HEAD`'s short SHA (`git log -1 --format=%h`, the same `<sha>` every `code files` header prints): every command and citation in this run uses it, so the run reads one commit even if `HEAD` moves.
2. List existing concept note slugs (`.lc-course/docs/concepts/*.md`, the filename without `.md`) with each note's `title:` and `category:` line, ADR titles (`.lc-course/docs/decisions/*.md`), and existing openings (`.lc-course/docs/course/*/`). Every subagent gets this list, to reuse names and match existing notes.
3. List the entry points from the tree: the commands, routes, jobs, pages and hooks this project's users and tools invoke, plus the test suite as one. `usage` counts against this list in every area, so fix it here, once.
4. Split the tree into areas: one per module or top-level directory of source, plus the tests, the build and platform config, and the design docs (a design doc, architecture decision records (ADRs), the README). Skip generated, vendored and lock files. Merge areas too small to teach anything alone into their neighbour; split an area whose files pass 100,000 chars by subdirectory. The tree is the whole input for this split; do not assume a language or framework.
5. Before fanning out, ask one question whose text lists the areas, one line each (paths, file count): **Harvest these (Recommended)**, **Drop some** or **Merge some**. On Drop or Merge, ask which with multi-select questions of up to 4 areas each, then apply the answer and ask again until the user picks Harvest these.

## 3. Harvest each area

Launch one subagent per area with the `Agent` tool, in parallel. A subagent sees only its prompt and shares the filesystem, so its prompt carries everything it needs: the commit `<sha>`, the area's paths, the entry-point list, the existing notes list from step 2, the command form above, and the rules below. Each subagent:

1. Runs `code --rev <sha> files <path>...` for its area's files, grouping calls under 100,000 chars. `--rev` goes before the subcommand. It never reads `.lc-course/docs/course/`: openings are outputs of this run, not evidence. It reads a `.lc-course/docs/concepts/` note only after matching a candidate to it (step 5).
2. Runs `code --rev <sha> history <path>...` for the area, then every page the `page N of M` header names (`--page N`). Where a message hints at a reason, it may read that commit's diff with `git show <sha> -- <path>`.
3. Finds the concepts the code relies on: the techniques it repeats, the libraries and platform features it uses, the reasons its history states. Also concepts no line shows but the code depends on, such as a framework's internals or why one technology over its alternatives; weigh whether an engineer on this repo needs them.
4. Writes candidate concept notes, following the rules in step 4, as one JSON list to `.lc-course/staged/harvest-<sha>-<area>.json`, then runs `notes --check <file>` without `--session` and fixes the payload until it passes. A note it cannot pass without inventing something is dropped.
5. Matches each candidate against the existing notes list: a candidate that teaches the same concept as an existing note gets `updates: <slug>`, keeping its `category` and `part`. A concept an existing note already covers is still a candidate, never skipped: the outline is built from candidates, so a skipped concept is a lost topic. Such an update copies the existing note's `explanation`, `why_it_came_up`, `rubric`, `category`, `part` and `tags` word for word, except the rubric's `usage`, which it regrades against this run's entry-point list (entry points come and go, so a copied count goes stale), and replaces only its old code refs into the files it re-cites at `<sha>` (leave `replace_code` unset, so refs into other areas' files stay); an update replaces the note's text, so rewording an unchanged lesson is churn the user must review. Change the text only where the cited code contradicts it, and say which sentence and why in the reply.
6. Stages every candidate. Returns only: the staged file's path, whether `notes --check` passed, each update whose text it changed (slug, sentence, why), and any decision a commit states with its alternatives, as a candidate for `/decision`. The notes themselves are read from the staged file in step 5. Subagents never write notes, ADRs or openings.

If a subagent fails or returns nothing, rerun it once; then tell the user which area is missing and go on.

## 4. Note rules

Follow the concept note rules, rubric and examples in `${CLAUDE_PLUGIN_ROOT}/skills/learning-curve/SKILL.md` §3 "Concept notes" and "Rubric" (pass that section's text to each subagent), with these differences:

- **Code first.** Cite the code that shows the concept as `{"kind": "code", "ref": "<sha>:<path>:L<n>"}` or `L<n>-<m>`, using the header's `<sha>` and path and the `L<n>` markers. A range has one `L`. A commit message that states the reason is a second source, `{"kind": "commit", "ref": "<short sha>"}`. A concept the code touches only indirectly (a list's `key` prop for reconciliation) cites that code.
- **Context concepts.** A concept no line shows cites a non-code anchor instead: an ADR or a manifest entry is a tracked file, so it is a `code` ref (`<sha>:package.json:L<n>`, `<sha>:pyproject.toml:L<n>`); an external page is `{"kind": "doc", "ref": "https://…#section", "accessed": "YYYY-MM-DD"}`. Such a note is taught as context, with no In this repo part. Never cite a doc as proof that this repo uses something.
- **`session_ids`** is `[]`. There is no session. Old transcripts are read only if the user asks.
- **No `misconception`.** Code never shows the developer's mistake.
- **Rationale from evidence, not intent.** Write `why_it_came_up` as what the code needs the concept for. Look for a stated reason in commit messages and the design docs first. Without one, ground the reason in what the code shows and cite it: an import a module avoids, a fake a test passes in, a caller that depends on it. Never state an intent ("chosen because...") or `alternatives` that no commit or design doc states.
- **`usage`** counts the step 2 entry points whose execution passes through the concept. State the count in the reason, as in "2 of 9".
- Extract concept notes only; a decision needs alternatives weighed, so leave ADRs to `/decision` and `/learning-curve`.

## 5. Aggregate and review notes

1. Read every staged file. Merge candidates from different areas that teach the same concept into one note, joining their sources; keep the clearest explanation. Where two areas mapped one concept to different existing notes, pick the one that teaches it and point `updates` there. Where several areas update one note and more than one changed its text, keep one wording: the change the cited code backs, with the other areas' sources joined to it; report the dropped changes to the user.
2. Drop what step 8's footnote rule (3.3) covers, then rank the rest by the rubric. A concept is worth teaching if it is vital to this codebase, whatever its size. Regrade `centrality` across the whole pool and the existing notes of each category: a subagent sees one area, so it cannot apply the rubric's cap on 3s.
3. Write the merged list to `.lc-course/staged/code-<sha>-concepts.json` and run `notes --check <file>`. On errors, fix the payload from the cited code and rerun. For an `already exists` conflict, set that note's `updates` to the existing slug and rerun.
4. Do not show notes to the user (ADR 0104): they pick topics at the end with `/select`, never notes. Show the note count per category, and list the subagents' candidate decisions for `/decision`.

## 6. Outline

Group the kept notes into chapters, one topic each, in reading order, so that a later chapter can build on an earlier one's concepts. Notes lean towards what is unusual in a repo, so they never make an outline alone. Before placing them, list the **tasks** a developer does with the chapter's technology in this repo, commonest first, from the code itself (for migrations: create a table, add a column, change one, add a foreign key; for a query library: read data, write data, refresh after a write). Every task gets a section, whether or not a note covers it, and a quirk is placed after the task it complicates. A technology chapter opens with its basics: what it is and why use it over doing the job by hand, then writing the first one. Order the rest as the topic is taught, foundations first, not by how much the repo uses each. A section is one concept; several notes can support one section. Add the concepts an engineer needs under a topic that no note covers yet (a chapter on a web framework covers routing and middleware even if the repo uses only one of them) as **context** sections; sections backed by a code-citing note are **used** (taught deep, with an In this repo part). End with the capstone chapter: the data flow from entry point to storage, module responsibilities and which way imports run, and how to decide where new code belongs.

For each chapter give: a slug (lowercase words joined by `-`), one line on the topic, its sections (one concept each, with a slug, used or context, a level, and the notes behind it), the ADRs it cites, and the areas it spans. Grade each section's `level` with `/learning-curve`'s rubric anchor (`beginner`, `mid` or `senior`): by which level a typical engineer already knows the concept. Grade a concept no level reliably knows (a new tool, this codebase, evaluation methodology) `senior`, so every reader starts with it checked. A chapter's opening basics are graded `senior` too, since they teach this repo's own way of writing the thing: graded lower, they are hidden from the readers who asked for the course. Review the outline chapter by chapter, never as one list:

1. Ask one question per chapter, 4 chapters a call, in reading order. The question names the chapter, its one-line topic and its section titles with their levels. Options: **Keep (Recommended)**, **Merge into `<chapter>`** (the neighbour it overlaps most) and **Drop**. A rename, reorder or regrade comes back as `Other`: apply it and ask about that chapter again.
2. Skip a chapter you would not expect a reader to change (its sections all map to kept notes and it overlaps no other chapter); after the loop, ask once: **Keep the other N as drafted (Recommended)** or **Review them**, listing them in the question.
3. Ask one multi-select question of which chapters to write first, up to 4, the recommended ones marked `(Recommended)`: writing one chapter shows whether the openings teach before the rest is paid for. Steps 7 and 8 then run on that batch; after its review (step 8.7), ask **Write the next batch (Recommended)** or **Stop here**, naming the next chapters.

The user's outline stands; they pick topics at the end with `/select` (ADR 0104).

## 7. Research

For each section, find what the concept is from sources outside the repo before writing about it.

1. **Source order.** Official docs for the technology first (the library's, the platform's, the language's). Where none cover the concept, credible educational material: a textbook, course notes, a well-known reference. Never a forum answer or an unattributed blog post.
2. **Fetch, then cite.** Use `WebSearch` to find the page and `WebFetch` to read it. Cite only a page you fetched in this run, and only for what it says.
3. **Record** each source as a URL with the `#fragment` of the cited section and today's date as `accessed`. Take the fragment from the heading's `id` in the page's HTML (`curl -s <url> | grep -o 'id="[^"]*"'`), never from the heading text: `WebFetch` returns Markdown without ids, and a guessed fragment passes the format check but lands at the top of the page. A page without section anchors cannot be cited this way; find another page or tell the user.
4. **Quote only what you read.** `WebFetch` summarizes the part of a long page it did not return verbatim. Re-fetch that part before quoting or citing a claim from it.
5. **Versions.** Where the repo pins a version, read the docs for that version, or say in the section that the docs describe a newer one.
6. **Must-cover list.** Before writing a section, list from the sources the five to eight ideas a strong treatment of its concept must cover at the section's level, whether or not the repo uses them: what it is, how it is used, what it guarantees, and the behaviours an engineer hits in ordinary use (a temp file's permissions for an atomic replace, what a child process inherits, a hook's JSON output). Include what the reader would otherwise dig through the docs for: the parts of the thing and what each is for, the options people set, the defaults that surprise. The concept part covers each idea, or a footnote names it and links the source. Keep the list in your working notes, not in the opening.

Research one chapter at a time, just before its openings, not the whole outline up front.

## 8. Openings

Teach before quizzing: a chapter opens with the why, each section with the concept and how the repo uses it. Write them from the kept notes, the code they cite, the ADRs and the sources from step 7. Run `code --rev <sha> files` for the files a section explains; the subagents' reads are not in your context.

1. **Write once, for any reader.** A section is written once and shown to every level that keeps it checked, so never read the user's level. Assume what the section's own level implies and what earlier sections teach, nothing more. A basic the section needs and no earlier section teaches becomes its own `beginner` section in the outline, not an aside. A chapter's own topic is never a basic: a Pydantic chapter teaches what a model is, even to a senior.
2. **Chapter opening**, `.lc-course/docs/course/<chapter>/chapter.md`, in this order: the problem the topic solves in any project, in one or two sentences, not the repo's instance of it; the model of the topic, one paragraph naming the few parts every section builds on (for a shell chapter: a command line is split, expanded, redirected, run, and leaves an exit status; for a validation library: a model is defined, validates data in, is used, and dumps data out); one short paragraph on where this repo relies on it; then the sections in reading order, marking which ones the repo uses. Each section's line says which part of the model it covers. Add each new section to `.lc-course/docs/course/sections.txt` as `<chapter>/<section> <level>`, in the same reading order: `course list` fails on a section file the list misses.
3. **Section opening**, `.lc-course/docs/course/<chapter>/<section>.md`, one per section:
   1. **The concept**, in general, from the step 7 sources, in plain words, with no repo code: a reader who never opens this repo should be able to use the concept after reading it. Four steps:
      1. **Problem, and why use it.** The job the concept does or what goes wrong without it, as an engineer meets it in any project. For a library or tool, name what it does that you would otherwise write by hand, each benefit concrete ("two components asking for the same key share one request", not "better performance").
      2. **What it is.** The concept as a whole, before any rule: what it is, its parts by name and what each is for (a query: key, function, options, result), how it is written or invoked, how it is used, what goes in and what comes out, and what holds afterwards. Where it has a lifecycle, give it as numbered stages (a model is defined, validates, is used, dumps). Then one worked example of the ordinary path with real output, run in a scratch repo or shell, and the same example failing, so the reader sees both what it does and how it refuses. Then one contrast with the nearest tool the reader already knows (a dataclass for a Pydantic model, `os.system` for `subprocess.run`): what that tool does not do. Define each term in one clause at its first use in the course, and not again.
      3. **Rules.** Each rule is a consequence of what the concept is: its bold lead states the rule in words (no stage number or tag), then a worked example with real output shows it at once. Prefer rules a reader needs in any project (what is required, what is guaranteed, where the guarantee stops) over gotchas. At most five rules; the rest become footnotes. A rule that does not follow from this concept belongs in another section.
      4. No repo code here: the repo's lines belong in In this repo.

      One idea per paragraph. Paraphrase the sources and link them inline; the explanation is in plain words, and a quote is only a phrase the reader needs word for word (an error message, a flag's exact name). Teach what an engineer needs to use the concept in an ordinary project, whether or not this repo uses it; leave out history and options few projects need. The aim is a textbook's order (problem, what it is, consequences) at a reference card's length: at most about 900 words for the concept part, and no padding to reach it.
   2. **`## In this repo`**, for a used concept only. Show the code, never only a ref to it: a reader should not have to open a file to follow the section.
      1. One or two sentences on what the repo uses the concept for and its one repo-wide convention (a shared base class, a config line).
      2. **The code.** One to three blocks, the plainest real examples rather than the cleverest, each titled with its ref and copied word for word:

             ```php title="<sha>:<path>:L12-20"
             ```

         Name the language. A line holding only `...` (or `// ...`, `# ...`) stands for lines left out; indentation may be reduced. Add no comments of your own: `code refs` compares the block with the cited lines.
      3. **Walk through it** under each block: what each part is, in the concept's own terms, and what would change if it were missing or different.
      4. **How it connects**, where the concept spans files: one traced flow from the entry point a user or tool invokes to its result, step by step, each step with its ref. Place each ADR under the part of the code it shaped: the problem, the options weighed, the choice, linked as `../../decisions/NNNN-slug.md`.
      5. The notes, on one line in exactly this form, which is the only one `/quiz` reads: `Notes: [title](../../concepts/<slug>.md), [title](../../concepts/<slug>.md)`.
   3. **`## Write your own`**, for a used concept a developer writes (not for background such as a framework's internals): numbered steps to add a new one in this repo, each naming the command or the file to create and what goes in it, with the code for a small new example that follows the repo's conventions. Say it is an example, not code from the repo. End with how to check that it works.
   4. **`## Exercise`**, with Write your own: one small task of the same kind, solvable from this section alone, then one sentence on what a right answer contains, and where the repo has one, the ref to compare with.
   5. **`## Footnotes`**, if any: mechanics that serve the concept, one line each with a ref: a bug a test or the first run catches and that teaches no idea that carries over, a tool gotcha the code already handles, a language or library idiom. These are never concept notes.
   6. **`## Sources`**, last: one line per cited page, as `[Page title § Section](https://…#section), accessed YYYY-MM-DD`.
4. **Scope.** The capstone is the one chapter whose topic is this codebase, so its openings are about the repo itself and cover all of it; other openings cover only the code their concept spans. An opening is not a file-by-file dump: name a file only for its part in the concept.
5. **Cite code.** Cite `<sha>:<path>:L<n>` or `L<n>-<m>` wherever pointing at the line helps the reader follow the code. To show an invalid ref as an example, name its parts separately (the file, the commit, the line); written whole, `code refs` rejects it. Rationale is a reason a commit or design doc states, or a property the cited code shows.
6. **Check.** Run `code refs <file>...` on every opening. It checks the code refs, that In this repo shows a titled block, that each titled block is the cited lines, and that note links sit on a `Notes:` line; the Sources list is not checked. On errors, fix the opening from the cited code and rerun; stop on exit 1 and never leave a failing ref on disk.
7. **Review.** Check each opening against its must-cover list (step 7.6) and the chapter's task list (step 6), and add what is missing. Ask of each: could a reader now write one here without opening anything else? Then ask one question per chapter, 4 a call, naming its sections and the path of its openings: **Keep (Recommended)** or **Revise a section**. On Revise, ask which section with a question of up to 4 of them, take what to change from `Other`, revise, and rerun `code refs` after every change.

## 9. Write notes

1. Rerun `notes --check .lc-course/staged/code-<sha>-concepts.json`.
2. Run `notes <file>` once. It writes all notes or none. If the write fails, show the error and stop.
3. Add the notes each section leads into at the end of its In this repo part, on the `Notes:` line of step 8 (3.2.5), and rerun `code refs` on the changed openings.

End with a summary: the commit read, the areas harvested (and any that failed), notes written per category, the outline, the sources cited per chapter, the openings written, and what the user dropped. Run `course list` and say how many sections start unchecked at the user's level, since the site leaves those out. Then name the next command: `/learning-curve:select` to pick the topics they want.

## Regenerate a chapter

When the user asks to regenerate a chapter after the code changed, redo only that chapter:

1. The model check and step 1 (commit first) still apply.
2. Run `code files` for the chapter's key files only, at `HEAD`. No subagents.
3. Redo the chapter's outline (step 6) from its task list: keep the sections that hold up, add the tasks and basics no section teaches, merge or reorder the rest. When the old and new section lists differ, ask with both in the question: **Use the new list (Recommended)** or **Keep the old list**.
4. Research (step 7) each new section and each one whose sources miss part of its must-cover list; reuse the other `## Sources` as they are.
5. Rewrite its openings as in step 8 and update its lines in `sections.txt`, keeping every link to a supporting note, then run its check and review. A rewrite replaces any edits the user made to those files: ask **Rewrite (Recommended)** or **Stop** before writing, saying so in the question.
