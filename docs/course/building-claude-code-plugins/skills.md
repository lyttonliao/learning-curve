# Skills

## The concept

A skill is a `SKILL.md` file: YAML frontmatter between `---` markers, then Markdown instructions ([Extend Claude with skills § Frontmatter reference](https://code.claude.com/docs/en/skills#frontmatter-reference)). The frontmatter configures the skill; the body is the prompt Claude follows once the skill runs. Every field is optional, and only `description` is recommended, because Claude uses it to decide when the skill applies. Claude Code ignores a field name it does not recognize without reporting an error, so a misspelled field silently does nothing.

Skills replace custom commands for new plugins: a file in `.claude/commands/` accepts the same frontmatter fields except `name` and `paths` (same section), and the plugin layout says to prefer `skills/` over `commands/` ([Plugin manifest reference § Standard layout](https://code.claude.com/docs/en/plugins-reference#standard-layout)). In a plugin, a skill's command is namespaced under the plugin's name, as in `/learning-curve:code-lessons` ([§ Fields](https://code.claude.com/docs/en/plugins-reference#fields)).

**Who can start a skill.** By default both the user (by typing `/name`) and Claude (when the conversation matches the description) can. Two fields restrict this ([§ Control who invokes a skill](https://code.claude.com/docs/en/skills#control-who-invokes-a-skill)):

| Frontmatter | User can invoke | Claude can invoke | In context before invocation |
|---|---|---|---|
| (default) | Yes | Yes | Description |
| `disable-model-invocation: true` | Yes | Not on its own | Nothing |
| `user-invocable: false` | No | Yes | Description |

The body loads only when the skill is invoked. The docs' example for `disable-model-invocation` is `/deploy`: "You don't want Claude deciding to deploy because your code looks ready."

**What a skill may run.** `allowed-tools` lets Claude use the listed tools without a permission prompt once the skill is invoked ([§ Pre-approve tools for a skill](https://code.claude.com/docs/en/skills#pre-approve-tools-for-a-skill)). It grants; it does not restrict. Unlisted tools stay callable under the user's normal permission settings; blocking takes `disallowed-tools` or deny rules. The grant is short: in the main conversation it clears when the user sends a message after the invoking turn ends.

**Arguments and paths.** The body can use substitutions that Claude Code fills in before Claude reads it ([§ Available string substitutions](https://code.claude.com/docs/en/skills#available-string-substitutions)): `$ARGUMENTS` for what the user typed after the command, `$0`, `$1` for single arguments, and in a plugin skill `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_PLUGIN_DATA}`. `${CLAUDE_PLUGIN_ROOT}` is substituted both in the body and in `allowed-tools` Bash rules, so a rule can match the exact command the body tells Claude to run.

## In this repo

### Map

| Skill | Started by | `allowed-tools` | Job |
|---|---|---|---|
| `learning-curve` | User only | `Bash(uv run *)` | Turn queued sessions into ADRs and concept notes. |
| `code-lessons` | User only | `Bash(uv run *)`, `git status`, `git log`, `WebFetch`, `WebSearch` | Build course chapters from the code. |
| `select` | User only | `Bash(uv run *)` | Pick which notes the course covers. |
| `decision` | User or Claude | `Bash(uv run *)` | Record one ADR the user states. |

Every skill runs Python through one command form. The split: the model judges (which concept matters, how to word it), and code computes and enforces (schema, citations, safe writes), as in [ADR 0036](../../decisions/0036-the-llm-answers-rubric-questions-code-computes-importance.md).

### Traced flow: `/learning-curve` versus `/decision`

1. **At startup.** `learning-curve` sets `disable-model-invocation: true` (`ea5d59e:skills/learning-curve/SKILL.md:L1-6`):

   ```
   ---
   name: learning-curve
   description: Review queued Claude Code sessions and turn them into ADRs and concept notes for the course. Use when the user asks to review sessions, update the course, or extract decisions or concepts.
   disable-model-invocation: true
   allowed-tools: Bash(uv run *)
   ---
   ```

   So nothing of it is in Claude's context, and Claude cannot start it. `decision` leaves the field out and adds an `argument-hint` (`ea5d59e:skills/decision/SKILL.md:L1-6`):

   ```
   ---
   name: decision
   description: Record one architecture decision as an ADR from what the user states. Use when the user asks to log, record or write down a decision, especially one made outside this session's transcript.
   argument-hint: "[decision title]"
   allowed-tools: Bash(uv run *)
   ---
   ```

   Its description is in context, so "log this decision" in chat can start it.

   Decision: **who may start a skill** ([ADR 0054](../../decisions/0054-learning-curve-runs-only-when-the-user-types-it.md)). Model-invoked would let Claude start a review whenever the chat matches. A review is a sit-down activity, so `learning-curve` is user-only; `decision` is a one-off, and writing still waits for the user's yes.

2. **Invocation.** The user types `/decision Use SQLite for the queue`. The body loads, and Claude Code replaces `$ARGUMENTS` with `Use SQLite for the queue` (`ea5d59e:skills/decision/SKILL.md:L27`):

   ```
   Print the schema with `validate --schema`. Start from `$ARGUMENTS` and what the user has already said in this conversation. Ask only for what is still missing, in one message:
   ```

3. **Running code.** The body names the one command form (`ea5d59e:skills/decision/SKILL.md:L14`):

   ```
   uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>
   ```

   `Bash(uv run *)` matches it, so these calls run without a prompt during the invoking turn. Other Bash commands still ask.

   Decision: **the prompt lives in the skill** ([ADR 0043](../../decisions/0043-write-the-extraction-prompt-inside-the-skill-not-a-separate.md)). The extraction prompt could have been a separate `prompts/extract.md` the skill references. It is written in the skill body that sends it, so there is no second file to keep in sync.

## Footnotes

- `allowed-tools` grants only for the invoking turn. The review skills run over several user replies, so per the docs a `uv run` call in a later turn goes through the user's normal permission settings ([§ Pre-approve tools for a skill](https://code.claude.com/docs/en/skills#pre-approve-tools-for-a-skill)).
- `code-lessons` is the only skill that pre-approves `WebFetch` and `WebSearch` (`ea5d59e:skills/code-lessons/SKILL.md:L5`): its research step reads docs pages.

## Sources

- [Extend Claude with skills § Frontmatter reference](https://code.claude.com/docs/en/skills#frontmatter-reference), accessed 2026-12-18
- [Extend Claude with skills § Control who invokes a skill](https://code.claude.com/docs/en/skills#control-who-invokes-a-skill), accessed 2026-12-18
- [Extend Claude with skills § Pre-approve tools for a skill](https://code.claude.com/docs/en/skills#pre-approve-tools-for-a-skill), accessed 2026-12-18
- [Extend Claude with skills § Available string substitutions](https://code.claude.com/docs/en/skills#available-string-substitutions), accessed 2026-12-18
- [Plugin manifest reference § Standard layout](https://code.claude.com/docs/en/plugins-reference#standard-layout), accessed 2026-12-18
- [Plugin manifest reference § Fields](https://code.claude.com/docs/en/plugins-reference#fields), accessed 2026-12-18
