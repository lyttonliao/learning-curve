# Manifest and skills

What Claude Code loads from this folder, and how a skill reaches the Python code.

## Map

| Piece | Code | Job |
|---|---|---|
| Manifest | `.claude-plugin/plugin.json` (`dc43fca:.claude-plugin/plugin.json:L1-5`) | Names the plugin. Claude Code finds `skills/` and `hooks/` by convention, so the manifest lists neither. |
| Skill frontmatter | `skills/learning-curve/SKILL.md` (`dc43fca:skills/learning-curve/SKILL.md:L1-6`) | `description` (loaded at startup), `disable-model-invocation`, `allowed-tools`. |
| Skill body | `skills/learning-curve/SKILL.md` (`dc43fca:skills/learning-curve/SKILL.md:L14`) | The prompt: the steps the model follows, and the one command form it runs. |
| User-only skills | `code-lessons`, `learning-curve`, `select` (`dc43fca:skills/code-lessons/SKILL.md:L4`) | `disable-model-invocation: true`: only a typed command starts them. |
| Model-invocable skill | `decision` (`dc43fca:skills/decision/SKILL.md:L1-6`) | No such flag, so "log this decision" in chat can start it. |

## Traced flow: `/learning-curve`, from typed command to a CLI call

1. At startup Claude Code reads every skill's frontmatter. Only `description` goes into the model's context; the body loads when the skill starts.
2. The user types `/learning-curve`. Because of `disable-model-invocation: true` (`dc43fca:skills/learning-curve/SKILL.md:L4`), this is the only way it starts.
3. The body loads as instructions. `allowed-tools: Bash(uv run *)` (`dc43fca:skills/learning-curve/SKILL.md:L5`) pre-approves the one command shape the skill needs, so the review runs without a permission prompt per call.
4. Every step runs `uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>` (`dc43fca:skills/learning-curve/SKILL.md:L14`). `CLAUDE_PLUGIN_ROOT` is where the plugin is installed, so the skill runs the plugin's own Python environment from inside any project.
5. The skill does the judgment (which concepts matter, how to word them) and stages JSON. The CLI does the rules (schema, citations, safe writes). That split is ch1's boundary, seen from the plugin side.

## Footnotes

- `--project` points `uv` at the plugin's `pyproject.toml` while the working directory stays the user's project, so `--root` defaults to the right place.
