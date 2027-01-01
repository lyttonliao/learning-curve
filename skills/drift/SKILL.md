---
name: drift
description: Review concept notes whose cited code changed since they cited it, rule each lesson unchanged, changed or gone, and re-cite the kept ones at HEAD. Use when the user asks to check notes against the current code, find stale notes, or re-cite notes after a refactor.
disable-model-invocation: true
allowed-tools: Bash(uv run *), Bash(git status *), Bash(grep *)
---

# Drift review

A code ref is pinned to a commit, so a note can go stale when its file changes. The code gathers the diffs; you judge whether each note's lesson still holds. A diff alone does not answer that: a rename keeps the lesson, a changed tradeoff alters it, a deleted feature ends it.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## Asking the user

Every choice in this skill goes to the user through `AskUserQuestion`, never as a question at the end of a reply: do the reasoning first, so the user only picks. Put the recommended option first, with `(Recommended)` in its label. Each question must read on its own, since the dialog can hide the reply above it: name the chapter, area, note or decision it is about. Limits: at most 4 questions a call and 2 to 4 options a question; the dialog adds `Other` for free text, so never add an option for it. An answer only the user can author (an ADR's fields) is asked in a reply instead. End the skill with one line naming the next command to type, such as `/learning-curve:select`, and why.

## 1. Commit first

New refs cite `HEAD`, so uncommitted edits cannot be cited. Run `git status --porcelain`. Plugin output is never the user's to commit: everything the plugin writes belongs under `.lc-course/`, which ignores itself. If the list holds a path the plugin wrote elsewhere (a `.course/` from plugin 0.2.0 or earlier, a `.cache/` from Zensical), append it to `.git/info/exclude`, which ignores it in this clone without editing the project's `.gitignore`; tell the user which paths, and leave them out of the list. If anything else remains, tell the user which files are uncommitted and ask them to commit (or stash) and rerun. Stop.

## 2. Find stale notes

1. List the notes that cite code: `grep -l '"kind": "code"' .lc-course/docs/concepts/*.md`.
2. Run `code drift <note>` on each, one at a time: every diff is the whole file's, and several notes often cite the same file. A note that prints nothing is current; skip it.
3. On exit 1, show the errors and stop. A ref whose commit is gone (after a rebase) needs the user to re-cite it by hand.

`code drift` prints `# <note>`, then for each changed file the note's refs into it, then the diff from the ref's commit to `HEAD`. A diff that starts with `rename from` / `rename to` is a moved file.

## 3. Judge each note

For each stale note, read the note and its diff, then run `code files <path>` for the file at `HEAD` (the new path if it moved), so the new line numbers come from the digest. Find each cited block there by its content (the function, class or test name and its body), never by shifting the old line numbers: an edit above it moves it by an amount you cannot see in the diff. Rule one verdict:

- **Unchanged:** the code the note teaches is still there and still works the way the note says; it moved, was renamed, or the edits are elsewhere in the file. Example: `blob_lines` gained a docstring and shifted 3 lines down.
- **Changed:** the code is there but the lesson no longer reads true: the tradeoff, the mechanism or the reason differs. Example: a check that failed on the first error now collects every error.
- **Gone:** the code the note teaches no longer exists. Before ruling it, search the `HEAD` tree for the function, class or idea under another name or file (`code tree`, then `code files`): a file that was split or mostly rewritten shows as deleted, not renamed.

Judge only from the diff, the `HEAD` code, commit messages and the project's design docs. Never invent a reason for a change.

## 4. Stage updates

For every unchanged or changed note, stage a concept with `updates: <slug>`. All of them go in one JSON list at `.lc-course/staged/drift-<short sha of HEAD>.json`.

- Copy `title`, `kind`, `category`, `part`, `rubric` and `tags` from the note's front matter, and `explanation` and `why_it_came_up` from its sections.
- **Sources:** list every code location the lesson still needs, at `HEAD`, as `{"kind": "code", "ref": "<sha>:<path>:L<n>-<m>"}` from the `code files` header and markers. Set `"replace_code": true`, so they replace all of the note's old code refs: a location you leave out is lost, and a renamed file leaves no ref to its old path. Transcript, commit and doc sources stay without being listed.
- `session_ids` is `[]`; the note's sessions are kept. Omit `misconception`; the note's is kept.
- **Unchanged:** keep `explanation` and `why_it_came_up` verbatim, except an identifier the code renamed: update its name, and nothing else.
- **Changed only:** in `explanation` and `why_it_came_up`, edit only the sentences the change made false; keep every other sentence verbatim. Regrade a rubric dimension only if the change moves it (state why in its reason).

A gone note gets no payload. Never delete a note.

Run `notes --check <file>` without `--session`. On errors, fix the payload from the digest and rerun.

## 5. Review with the user

Show one row per stale note: slug, verdict, and one line on what changed in the code. Under it, list each new code ref with the first line it cites, so a ref that lands on the wrong function shows. For a changed note, also show the old and new `explanation`. For a gone note, say what you searched for. Then ask one question per note, 4 a call, naming the note and its verdict: **Accept (Recommended)** or **Drop from the payload**; an overruled verdict or an edit comes back as `Other`. Rerun `notes --check` after every change. Write nothing before every note is answered.

## 6. Write

Run `notes <file>` once. It writes all notes or none. If it fails, show the error and stop.

Then run `code drift` on each written note: it must print nothing. End with a summary: the commit cited, each note's verdict, and the gone notes left for the user to delete or keep.
