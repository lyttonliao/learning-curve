---
name: select
description: Let the user choose which topics go into their course, by whole chapter or single section. Use when the user asks to pick, choose, select or change what their course covers.
disable-model-invocation: true
allowed-tools: Bash(uv run *)
---

# Select course topics

The user picks topics after every section is written, so they choose from all of them (ADR 0104). The user picks chapters, then, only if they want, single sections, and each choice is saved with the CLI. Notes are not shown: they follow their section's pick.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## Asking the user

Every choice in this skill goes to the user through `AskUserQuestion`, never as a question at the end of a reply: do the reasoning first, so the user only picks. Put the recommended option first, with `(Recommended)` in its label. Each question must read on its own, since the dialog can hide the reply above it: name the chapter, area, note or decision it is about. Limits: at most 4 questions a call and 2 to 4 options a question; the dialog adds `Other` for free text, so never add an option for it. An answer only the user can author (an ADR's fields) is asked in a reply instead. End the skill with one line naming the next command to type, such as `/learning-curve:select`, and why.

## 1. List

Run `course list`. It prints one header per chapter, then that chapter's sections in reading order, one `chapter/section` id per line:

    building-python-clis
      [ ] building-python-clis/exit-codes
      [x] building-python-clis/calling-subprocesses

- `[x]` is in the course, `[ ]` is left out. A section starts `[ ]` when it is below the user's level; it is still there to pick.
- If it fails with `config.json missing` or `has no valid level`, ask the user's level (**beginner**, **mid** or **senior**), run `course init --level <level>`, then list again.
- If it fails on `sections.txt`, show the error and stop: `.lc-course/docs/course/sections.txt` lists every section in reading order, and fixing it is a course edit, not a pick.

## 2. Ask

1. Ask once, listing one line per chapter in the printed (reading) order with how many of its sections are checked, such as `building-python-clis: 1 of 7`: **Keep these picks (Recommended)** or **Choose chapters**. On Keep, go to step 4.
2. On Choose, ask multi-select questions of up to 4 chapters each, 4 questions a call, labelled with the chapter and its count: a ticked chapter is checked whole, an unticked one unchecked whole.
3. Then ask **Done (Recommended)** or **Fine-tune sections**. On Fine-tune, ask which chapter, then a multi-select question of its sections, up to 4 each, ticked as they are now.

## 3. Apply the user's choices

- A whole chapter: run `course check` or `course uncheck` with every id listed under that header, in one call.
- Single sections: run it with those ids.
- Take ids only from the latest `course list` output; never type one from memory. An unknown id fails the whole call and saves nothing: list again and retry.
- Never edit `.lc-course/selection.json` yourself. The CLI keeps an id in only one of its two lists.

After each change, run `course list` again and put the updated counts in the next question. Repeat until the user picks Done.

## 4. Finish

Summarize: per chapter, how many sections are checked. Name the next command: `/learning-curve:site` to read them, or `/learning-curve:quiz`, which asks about the checked sections only.
