---
name: select
description: Let the user choose which concept notes go into their course, by whole category or single note. Use when the user asks to pick, choose, select or change what their course covers.
disable-model-invocation: true
allowed-tools: Bash(uv run *)
---

# Select course notes

The user decides what they learn before a course is generated. Show the notes grouped by part and category, let the user check or uncheck whole groups or single notes, and save each choice with the CLI.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## 1. List

Run `course list`. It prints one header per group, `<part> / <category>`, then that group's notes in course order, one slug per line:

    fundamentals / Testing
      [x] break-the-code-on-purpose-to-prove-a-test-guards-it
      [ ] a-negative-test-must-assert-why-it-failed

- `[x]` is in the course, `[ ]` is left out. A note starts `[ ]` when it is below the user's level; it is still there to pick.
- If it fails with `config.json missing` or `has no valid level`, ask the user their level (`beginner`, `mid`, `senior` or `staff`), run `course init --level <level>`, then list again.

## 2. Show the groups

Show one line per group: the header and how many of its notes are checked, such as `fundamentals / Testing: 4 of 6`. Keep the printed order; it is the course order. Show a group's notes only when the user opens it, by slug with its checkbox.

## 3. Apply the user's choices

- A whole group: run `course check` or `course uncheck` with every slug listed under that header, in one call.
- Single notes: run it with those slugs.
- Take slugs only from the latest `course list` output; never type one from memory. An unknown slug fails the whole call and saves nothing: list again and retry.
- Never edit `.course/selection.json` yourself. The CLI keeps a slug in only one of its two lists.

After each change, run `course list` again and show the updated counts. Repeat until the user says they are done.

## 4. Finish

Summarize: per group, how many notes are checked. Course generation does not exist yet, so stop there.
