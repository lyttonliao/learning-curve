---
name: decision
description: Record one architecture decision as an ADR from what the user states. Use when the user asks to log, record or write down a decision, especially one made outside this session's transcript.
argument-hint: "[decision title]"
allowed-tools: Bash(uv run *)
---

# Record a decision

Write one decision the user states as an ADR in `.lc-course/docs/decisions/`. The user is the only source: never fill a gap with your own rationale.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## Asking the user

Every choice in this skill goes to the user through `AskUserQuestion`, never as a question at the end of a reply: do the reasoning first, so the user only picks. Put the recommended option first, with `(Recommended)` in its label. Each question must read on its own, since the dialog can hide the reply above it: name the chapter, area, note or decision it is about. Limits: at most 4 questions a call and 2 to 4 options a question; the dialog adds `Other` for free text, so never add an option for it. An answer only the user can author (an ADR's fields) is asked in a reply instead. End the skill with one line naming the next command to type, such as `/learning-curve:select`, and why.

## 1. Source

Settle the source before asking for anything else, so a user with no source does not fill in every field for nothing.

- A pull request the user names: `{"kind": "pr", "ref": "#42"}` or its URL.
- A commit the user names: `{"kind": "commit", "ref": "4b86f14"}`. Never use `inferred`: it marks a decision reconstructed from history, not one the user stated.

If `$ARGUMENTS` and the conversation name neither, ask for one PR or commit and nothing else. If the user has neither, do not cite this session: its transcript is still growing, so no line ref into it holds. Tell the user to run `/learning-curve` after this session ends, which extracts the decision from the archived transcript. Then stop.

## 2. Collect fields

Print the schema with `validate --schema`. Start from `$ARGUMENTS` and what the user has already said in this conversation. Ask only for what is still missing, in one message:

- `title`
- `context`: the problem and its constraints
- `options_considered`: at least two, each a `name` and a one-line `summary`
- `chosen`: must equal one option's `name` exactly
- `tradeoffs`: what the choice gives up
- `status`: `accepted`, or `provisional` if the user calls it temporary; a provisional decision also needs `upgrade_trigger` (what would make you revisit it)

Never propose options, tradeoffs or an upgrade trigger the user did not give. If the user asks you to suggest one, label it as your suggestion and use it only once they accept it.

Set `date` to today.

## 3. Validate, confirm, write

1. Write the payload to `.lc-course/staged/decision.json` and run `validate .lc-course/staged/decision.json`. Fix errors by asking the user, not by guessing.
2. Ask with the ADR fields, as they will be written, in the question: **Write it (Recommended)** or **Edit**; an edit comes back as `Other`.
3. Only after the user picks Write it, run `adr .lc-course/staged/decision.json` and print the path it returns.
