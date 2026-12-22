# Manifest and layout

## The concept

Claude Code finds a plugin's parts by where they sit in the plugin directory. Each component type has a default location: skills in `skills/<name>/SKILL.md`, hooks in `hooks/hooks.json`, subagents in `agents/`, MCP servers in `.mcp.json` ([Plugin manifest reference § Standard layout](https://code.claude.com/docs/en/plugins-reference#standard-layout)). A plugin that keeps to these locations needs no configuration to be loaded.

The manifest, `.claude-plugin/plugin.json`, is optional. Without it, Claude Code loads what it finds in the standard layout and takes the name from the directory when the plugin is loaded with `--plugin-dir` ([§ Manifest file](https://code.claude.com/docs/en/plugins-reference#manifest-file)). `name` is the only required key, and every component is namespaced under it ([§ Fields](https://code.claude.com/docs/en/plugins-reference#fields)). You write a manifest for metadata, a component outside its default directory, `userConfig`, or an inline component definition. Only the manifest goes inside `.claude-plugin/`; `skills/`, `commands/` and `hooks/` sit at the plugin root.

Example: a plugin that keeps its skills in `extra-skills/` must say so with `"skills": ["./extra-skills/"]` in the manifest. Moved without that line, the skills do not load.

Three path variables let plugin files point at things without knowing where they were installed ([§ Environment variables](https://code.claude.com/docs/en/plugins-reference#environment-variables)):

| Variable | Resolves to | Use it for |
|---|---|---|
| `${CLAUDE_PLUGIN_ROOT}` | The installed version's directory | Scripts and config bundled with the plugin |
| `${CLAUDE_PLUGIN_DATA}` | `~/.claude/plugins/data/<id>/`, kept across updates | Installed dependencies, caches |
| `${CLAUDE_PROJECT_DIR}` | The project root | Project-local files |

`${CLAUDE_PLUGIN_ROOT}` changes when the plugin updates, so state written there is lost on the next update. The docs point persistent files at `${CLAUDE_PLUGIN_DATA}` instead.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Manifest | `ea5d59e:.claude-plugin/plugin.json:L1-5` | `name`, `version`, `description`. No component keys: everything is at its default location. |
| Skills | `skills/<name>/SKILL.md` | 4 skills: `learning-curve`, `code-lessons`, `select`, `decision`. |
| Hooks | `ea5d59e:hooks/hooks.json:L1-14` | One `SessionEnd` hook. |
| Python package | `learning_curve/`, `ea5d59e:pyproject.toml:L1-7` | The code skills and hooks call. Not a plugin component: Claude Code does not load it, the commands below run it. |

### Traced flow: how a skill reaches Python from any project

1. Claude Code loads the plugin. The manifest has no component keys, so Claude Code reads `skills/` and `hooks/hooks.json` at their default paths (`ea5d59e:.claude-plugin/plugin.json:L1-5`):

   ```
   {
     "name": "learning-curve",
     "version": "0.1.0",
     "description": "Turns Claude Code sessions into concept notes, quizzes, and decision records."
   }
   ```

   The directory it reads:

   ```
   .claude-plugin/plugin.json
   skills/learning-curve/SKILL.md      (also code-lessons, select, decision)
   hooks/hooks.json
   learning_curve/                     not a component; run by the commands below
   pyproject.toml, uv.lock
   ```

2. A skill's body gives the one command form it runs (`ea5d59e:skills/learning-curve/SKILL.md:L14`):

   ```
   uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>
   ```

   The hook runs the same form on `SessionEnd`. Its one-line `command`, split here for reading (`ea5d59e:hooks/hooks.json:L8`):

   ```
   LOG="$HOME/.learning-curve/hook.log"; mkdir -p "$HOME/.learning-curve" && {
     echo "$(date -u +%FT%TZ) [$$] started" >> "$LOG";
     uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.course session-end 2>>"$LOG";
     rc=$?; echo "$(date -u +%FT%TZ) [$$] finished exit=$rc" >> "$LOG"; }
   ```

   Claude Code expands `${CLAUDE_PLUGIN_ROOT}` to the installed plugin directory.

3. `--project` makes `uv` use the plugin's own `pyproject.toml` and lock file, while the working directory stays the user's project (`ea5d59e:pyproject.toml:L1-7`):

   ```
   [project]
   name = "learning-curve"
   version = "0.1.0"
   requires-python = ">=3.12"
   dependencies = [
       "pydantic>=2.14.3",
   ]
   ```

   The user's project needs no Python setup.

4. The code writes its state outside the plugin directory: `.course/` in the user's project, and `~/.learning-curve/hook.log` from the hook command above. The code keeps no state under `${CLAUDE_PLUGIN_ROOT}`. The one thing there is uv's `.venv`, created by `uv run --project`; uv rebuilds it in the new directory after an update, so the first hook run after an update is slower.

## Footnotes

- `version` is set (`ea5d59e:.claude-plugin/plugin.json:L3`). The docs say setting it keeps users on that version until it changes ([§ Fields](https://code.claude.com/docs/en/plugins-reference#fields)), so a release needs a bump.
- `claude plugin validate <dir>` is the authoritative manifest check ([§ Validate the manifest](https://code.claude.com/docs/en/plugins-reference#validate-the-manifest)); see [Testing and debugging](testing-and-debugging.md).

## Sources

- [Plugin manifest reference § Standard layout](https://code.claude.com/docs/en/plugins-reference#standard-layout), accessed 2026-12-18
- [Plugin manifest reference § Manifest file](https://code.claude.com/docs/en/plugins-reference#manifest-file), accessed 2026-12-18
- [Plugin manifest reference § Fields](https://code.claude.com/docs/en/plugins-reference#fields), accessed 2026-12-18
- [Plugin manifest reference § Environment variables](https://code.claude.com/docs/en/plugins-reference#environment-variables), accessed 2026-12-18
- [Plugin manifest reference § Validate the manifest](https://code.claude.com/docs/en/plugins-reference#validate-the-manifest), accessed 2026-12-18
