---
name: select
description: Let the user choose which topics go into their course, by whole chapter or single section. Use when the user asks to pick, choose, select or change what their course covers.
disable-model-invocation: true
allowed-tools: Bash(uv run *)
---

# Select course topics

The user picks topics after every section is written, so they choose from all of them (ADR 0104). Show the sections grouped by chapter, let the user uncheck or check whole chapters or single sections, and save each choice with the CLI. Notes are not shown: they follow their section's pick.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## 1. List

Run `course list`. It prints one header per chapter, then that chapter's sections in reading order, one `chapter/section` id per line:

    building-python-clis
      [ ] building-python-clis/exit-codes
      [x] building-python-clis/calling-subprocesses

- `[x]` is in the course, `[ ]` is left out. A section starts `[ ]` when it is below the user's level; it is still there to pick.
- If it fails with `config.json missing` or `has no valid level`, ask the user their level (`beginner`, `mid` or `senior`), run `course init --level <level>`, then list again.
- If it fails on `sections.txt`, show the error and stop: `.lc-course/docs/course/sections.txt` lists every section in reading order, and fixing it is a course edit, not a pick.

## 2. Show the chapters

Show one line per chapter: its header and how many of its sections are checked, such as `building-python-clis: 1 of 7`. Keep the printed order; it is the reading order. Show a chapter's sections only when the user opens it, by id with its checkbox.

## 3. Apply the user's choices

- A whole chapter: run `course check` or `course uncheck` with every id listed under that header, in one call.
- Single sections: run it with those ids.
- Take ids only from the latest `course list` output; never type one from memory. An unknown id fails the whole call and saves nothing: list again and retry.
- Never edit `.lc-course/selection.json` yourself. The CLI keeps an id in only one of its two lists.

After each change, run `course list` again and show the updated counts. Repeat until the user says they are done.

## 4. Finish

Summarize: per chapter, how many sections are checked. `/quiz` asks about the checked sections only.
