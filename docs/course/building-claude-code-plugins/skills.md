# Skills

## The concept

A procedure you want Claude to follow, such as a release checklist or a review routine, either gets pasted into chat each time or lives in `CLAUDE.md`, where it is loaded into every session whether the task needs it or not. A skill stores the procedure once and loads it only when it is used.

### What a skill is

A skill is a `SKILL.md` file: YAML frontmatter between `---` markers that configures it, then a Markdown body that is the prompt Claude follows ([Extend Claude with skills § Frontmatter reference](https://code.claude.com/docs/en/skills#frontmatter-reference)). Every field is optional; `description` is the one the docs recommend, because Claude uses it to decide when the skill applies. In a plugin, each skill is a directory under `skills/`, and `skills/greet/SKILL.md` in plugin `hello` runs as `/hello:greet` ([§ How a skill gets its command name](https://code.claude.com/docs/en/skills#how-a-skill-gets-its-command-name)). Its life has four stages:

1. **Define.** You write the frontmatter and the body.
2. **List.** At session start Claude Code puts each skill's description in Claude's context, not its body, so Claude knows the skill exists ([§ Control who invokes a skill](https://code.claude.com/docs/en/skills#control-who-invokes-a-skill)).
3. **Invoke.** The user types the command at the start of a message, or Claude, matching the request to a description, invokes the skill itself ([§ Where you write the skill's name](https://code.claude.com/docs/en/skills#where-you-write-the-skills-name)).
4. **Render and follow.** Claude Code fills in placeholders such as `$ARGUMENTS`, then the rendered body enters the conversation as one message and stays there on later turns; Claude Code does not re-read the file ([§ Available string substitutions](https://code.claude.com/docs/en/skills#available-string-substitutions), [§ Skill content lifecycle](https://code.claude.com/docs/en/skills#skill-content-lifecycle)).

`hello`'s `greet` skill:

```
---
description: Greets the user by name. Use when the user asks to be greeted.
---
Greet $ARGUMENTS in one sentence.
```

Run in a headless session with the plugin loaded:

```
$ claude -p "/hello:greet Ada" --plugin-dir ../hello --model haiku
Hello, Ada! It's a pleasure to meet you.
```

The session transcript shows what Claude received: `Greet Ada in one sentence.`, after a line naming the skill's base directory. The same skill with its key misspelled as `descripton:` still loads, because Claude Code ignores a field name it does not recognize without an error. Validation shows the cost:

```
⚠ Found 1 warning:
  ❯ description: No description in frontmatter, so Claude won't see this skill listed in local sessions. Add one, or set description: "" to keep it unlisted.
```

**What `CLAUDE.md` does not do.** `CLAUDE.md` loads in full at every session start; a skill's body loads only when it is used, so a long procedure costs almost nothing until it is needed ([Extend Claude with skills](https://code.claude.com/docs/en/skills#page-title)). `CLAUDE.md` also takes no arguments and cannot pre-approve tools. Keep facts that hold for every task in `CLAUDE.md`; move a procedure into a skill.

### Rules

**The description is the trigger.** Claude chooses a skill from its listed description alone, so put the main use case first: the description and `when_to_use` together are cut at 1,536 characters in the listing. With no `description`, Claude Code lists the body's first non-empty line instead ([§ Frontmatter reference](https://code.claude.com/docs/en/skills#frontmatter-reference)).

**`disable-model-invocation: true` takes the skill out of Claude's hands.** Its description leaves Claude's context, so only the user can start it; the docs' example is a deploy, where you do not want Claude deciding to deploy because the code looks ready ([§ Control who invokes a skill](https://code.claude.com/docs/en/skills#control-who-invokes-a-skill)). `hello`'s `release` skill sets it. Asked "Please release v1.2.", Claude never invoked it: it listed the project files, tried to run its tests, then asked what a release should do. `/hello:release v1.2` ran it and printed `Release v1.2 started`. `user-invocable: false` is the reverse: Claude can invoke the skill, the user cannot.

**A typed name runs only at the start of a message.** `/deploy staging` runs the skill. In `go ahead and /deploy to staging`, nothing runs directly: the name counts as permission, and Claude judges from the wording whether to run it ([§ Where you write the skill's name](https://code.claude.com/docs/en/skills#where-you-write-the-skills-name)).

**Placeholders are filled before Claude reads the body.** `$ARGUMENTS` is the whole typed string; `$0`, `$1` are single arguments split with shell-style quoting, and an indexed placeholder with no matching argument stays in the text unchanged. In a plugin skill, `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_PLUGIN_DATA}` are filled both in the body and in `allowed-tools` Bash rules, so a rule can match the exact command the body tells Claude to run ([§ Available string substitutions](https://code.claude.com/docs/en/skills#available-string-substitutions)).

**`allowed-tools` grants, briefly, and never blocks.** It lets Claude use the listed tools without a permission prompt once the skill is invoked. Unlisted tools stay callable under the user's normal permission settings; to block, use `disallowed-tools` or deny rules. In the main conversation, the grant clears when the user sends a message after the invoking turn ends, though the body stays in context ([§ Pre-approve tools for a skill](https://code.claude.com/docs/en/skills#pre-approve-tools-for-a-skill)).

## In this repo

Every skill turns a model's judgment into JSON and hands it to a Python CLI that validates and writes it: the model judges, code computes and enforces ([ADR 0036](../../decisions/0036-the-llm-answers-rubric-questions-code-computes-importance.md)). The repo-wide convention is one command form in every body, which one `allowed-tools` rule, `Bash(uv run *)`, pre-approves.

### Map

| Skill | Invoked by | `allowed-tools` | Job |
|---|---|---|---|
| `learning-curve` | User only | `Bash(uv run *)` | Turn queued sessions into ADRs and concept notes. |
| `code-lessons` | User only | `Bash(uv run *)`, three `git` rules, `Agent`, `WebFetch`, `WebSearch` (`6c3f50b:skills/code-lessons/SKILL.md:L5`) | Build course chapters from the code. |
| `drift` | User only | `Bash(uv run *)`, `Bash(git status *)`, `Bash(grep *)` (`6c3f50b:skills/drift/SKILL.md:L5`) | Re-check notes whose cited code changed. |
| `select` | User only | `Bash(uv run *)` | Pick which notes the course covers. |
| `decision` | User or Claude | `Bash(uv run *)` | Record one ADR the user states. |

### Traced flow: `/learning-curve` versus `/decision`

1. **Define.** `learning-curve` sets `disable-model-invocation: true` (`6c3f50b:skills/learning-curve/SKILL.md:L1-6`):

   ```
   ---
   name: learning-curve
   description: Review queued Claude Code sessions and turn them into ADRs and concept notes for the course. Use when the user asks to review sessions, update the course, or extract decisions or concepts.
   disable-model-invocation: true
   allowed-tools: Bash(uv run *)
   ---
   ```

   `decision` leaves the field out and adds an `argument-hint` (`6c3f50b:skills/decision/SKILL.md:L1-6`):

   ```
   ---
   name: decision
   description: Record one architecture decision as an ADR from what the user states. Use when the user asks to log, record or write down a decision, especially one made outside this session's transcript.
   argument-hint: "[decision title]"
   allowed-tools: Bash(uv run *)
   ---
   ```

2. **List.** Only `decision`'s description is in Claude's context, so "log this decision" in chat can start it; nothing of `learning-curve` is listed.

   Decision: **who may start a skill** ([ADR 0054](../../decisions/0054-learning-curve-runs-only-when-the-user-types-it.md)). Model-invoked would let Claude start a review whenever the chat matched. A review is a sit-down activity, so `learning-curve` is user-only; logging a decision is a one-off, so `decision` stays model-invoked, and writing still waits for the user's yes.

3. **Invoke and render.** The user types `/decision Use SQLite for the queue`. The bare name works because no other command uses it ([§ How a skill gets its command name](https://code.claude.com/docs/en/skills#how-a-skill-gets-its-command-name)). Claude Code replaces `$ARGUMENTS` with `Use SQLite for the queue` (`6c3f50b:skills/decision/SKILL.md:L27`):

   ```
   Print the schema with `validate --schema`. Start from `$ARGUMENTS` and what the user has already said in this conversation. Ask only for what is still missing, in one message:
   ```

4. **Follow.** The body names the command form (`6c3f50b:skills/decision/SKILL.md:L14`):

   ```
   uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>
   ```

   `${CLAUDE_PLUGIN_ROOT}` is already the install path when Claude reads it. `Bash(uv run *)` matches the command, so it runs without a prompt during the invoking turn; any other Bash command still asks.

   Decision: **the prompt lives in the skill** ([ADR 0043](../../decisions/0043-write-the-extraction-prompt-inside-the-skill-not-a-separate.md)). The extraction prompt could have been a separate `prompts/extract.md` the skill references. It is written in the body of the skill that sends it, so there is no second file to keep in sync.

Notes: [A skill's description is all Claude sees until the skill runs](../../concepts/a-skill-s-description-is-all-claude-sees-until-the-skill-run.md), [`allowed-tools` pre-approves; it never blocks](../../concepts/allowed-tools-pre-approves-it-never-blocks.md), [Skill placeholders are substituted before Claude reads the body](../../concepts/skill-placeholders-are-substituted-before-claude-reads-the-b.md)

## Footnotes

- The review skills run over several user replies, so a `uv run` call in a later turn goes through the user's normal permission settings: the grant has cleared ([§ Pre-approve tools for a skill](https://code.claude.com/docs/en/skills#pre-approve-tools-for-a-skill)).
- `code-lessons` is the only skill that pre-approves `WebFetch` and `WebSearch` (`6c3f50b:skills/code-lessons/SKILL.md:L5`): its research step reads docs pages.
- New plugins write skills, not `commands/`: a command is a single Markdown file with the same frontmatter, the older format ([Add components to a plugin § Commands](https://code.claude.com/docs/en/plugins/components#commands)).

## Sources

- [Extend Claude with skills](https://code.claude.com/docs/en/skills#page-title), accessed 2026-12-27
- [Extend Claude with skills § Frontmatter reference](https://code.claude.com/docs/en/skills#frontmatter-reference), accessed 2026-12-27
- [Extend Claude with skills § How a skill gets its command name](https://code.claude.com/docs/en/skills#how-a-skill-gets-its-command-name), accessed 2026-12-27
- [Extend Claude with skills § Control who invokes a skill](https://code.claude.com/docs/en/skills#control-who-invokes-a-skill), accessed 2026-12-27
- [Extend Claude with skills § Where you write the skill's name](https://code.claude.com/docs/en/skills#where-you-write-the-skills-name), accessed 2026-12-27
- [Extend Claude with skills § Available string substitutions](https://code.claude.com/docs/en/skills#available-string-substitutions), accessed 2026-12-27
- [Extend Claude with skills § Skill content lifecycle](https://code.claude.com/docs/en/skills#skill-content-lifecycle), accessed 2026-12-27
- [Extend Claude with skills § Pre-approve tools for a skill](https://code.claude.com/docs/en/skills#pre-approve-tools-for-a-skill), accessed 2026-12-27
- [Add components to a plugin § Commands](https://code.claude.com/docs/en/plugins/components#commands), accessed 2026-12-27
