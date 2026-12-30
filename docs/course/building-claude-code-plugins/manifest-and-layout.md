# Manifest and layout

## The concept

A Claude Code extension, such as a skill, a hook or a tool server, starts as a file in one project's `.claude/` directory. To use the same set in another project, or to give it to a teammate, you copy files by hand and keep the copies in step. A plugin makes the set one unit that Claude Code can find, name and load anywhere.

### What a plugin is

A plugin is a directory of components that Claude Code installs and loads as one unit; the components are what it adds to Claude Code, such as skills, subagents, hooks and MCP servers ([Plugins overview § Understand what a plugin is](https://code.claude.com/docs/en/plugins#understand-what-a-plugin-is)). Its life has four stages:

1. **Write.** Each component type has a default location under the plugin root: `skills/<name>/SKILL.md`, `agents/*.md`, `hooks/hooks.json`, `.mcp.json` ([Plugin manifest reference § Standard layout](https://code.claude.com/docs/en/plugins/manifest-reference#standard-layout)). The manifest, `.claude-plugin/plugin.json`, is optional, and `name` is its only required key ([§ Fields](https://code.claude.com/docs/en/plugins/manifest-reference#fields)). You write one for metadata, a component outside its default location, or user configuration ([§ Manifest file](https://code.claude.com/docs/en/plugins/manifest-reference#manifest-file)).
2. **Load.** When a session starts, or when you run `/reload-plugins`, Claude Code scans the default locations and any paths the manifest adds. It namespaces every component under the plugin's name: skill `greet` in plugin `hello` runs as `/hello:greet`. Without a manifest, the name comes from the marketplace entry, or from the directory name under `--plugin-dir` (same section).
3. **Run.** Each component then waits for its own trigger, covered in the next four sections. An enabled plugin is part of every session: the descriptions of skills and agents Claude can invoke sit in its context on every turn, its MCP servers run, and its hooks fire ([Plugins overview § What an enabled plugin adds to your sessions](https://code.claude.com/docs/en/plugins#what-an-enabled-plugin-adds-to-your-sessions)).
4. **Locate.** A plugin does not know where it will be installed, so its files refer to each other through path variables that Claude Code fills in ([§ Environment variables](https://code.claude.com/docs/en/plugins/manifest-reference#environment-variables)): `${CLAUDE_PLUGIN_ROOT}` is the installed directory, `${CLAUDE_PLUGIN_DATA}` a directory kept across updates, `${CLAUDE_PROJECT_DIR}` the project root.

A plugin named `hello`, with one of each component, the chapter's running example:

```
hello/
├── .claude-plugin/plugin.json      {"name": "hello", "version": "0.1.0", ...}
├── skills/greet/SKILL.md
├── skills/release/SKILL.md
├── agents/reviewer.md
├── hooks/hooks.json
├── .mcp.json
└── scripts/block-rm.sh, kb_server.py
```

`claude plugin validate` reads the directory the way the loader will. Its `Provides` list is what each file became once namespaced:

```
$ claude plugin validate ./hello
...
Provides:
  ❯ hooks: PreToolUse Bash command "\"${CLAUDE_PLUGIN_ROOT}/scripts/block-rm.sh\""
  ❯ hooks: SessionEnd command "echo ended >> \"${CLAUDE_PLUGIN_DATA}/log\""
  ❯ mcpServers: kb stdio uv ["run","-q","--with","mcp","python","${CLAUDE_PLUGIN_ROOT}/scripts/kb_server.py"]
  ❯ skills: hello:greet
  ❯ skills: hello:release
  ❯ agents: hello:reviewer
...
✔ Validation passed
```

The `scripts/` folder appears nowhere in the list: it is not a component, only files the hook and the server point at. The same plugin with two manifest mistakes, a `skills` path that does not exist and a misspelled `hooks` key, fails:

```
✘ Found 1 error:
  ❯ skills[0]: Path not found: ./extra-skills/. The runtime loader will report this as a load failure.
⚠ Found 1 warning:
  ❯ hookz: Unknown field 'hookz' — did you mean 'hooks'? Claude Code ignores unrecognized fields at load time, so this field has no effect.
✘ Validation failed
```

**What a `.claude/` directory does not do.** The same files work without a plugin: a skill in `~/.claude/skills/` is available in every project on your machine ([Plugins overview § Decide whether you need a plugin](https://code.claude.com/docs/en/plugins#decide-whether-you-need-a-plugin)). What loose files lack is the unit: no shared name prefix, no version, and no command a teammate runs to install the set and receive updates. Loose files suit your own setup; a plugin suits a setup you share, install in many projects or release in versions.

### Rules

**Only the manifest goes in `.claude-plugin/`.** `skills/`, `commands/` and `hooks/` sit at the plugin root ([§ Manifest file](https://code.claude.com/docs/en/plugins/manifest-reference#manifest-file)). A `skills/` directory placed inside `.claude-plugin/` loads a plugin whose skills are missing, with no error ([Create a plugin § The plugin loads but its skills are missing](https://code.claude.com/docs/en/plugins/create#the-plugin-loads-but-its-skills-are-missing)). A `CLAUDE.md` at the plugin root is not loaded either: a plugin carries instructions only as skills ([§ Standard layout](https://code.claude.com/docs/en/plugins/manifest-reference#standard-layout)).

**A manifest path adds to some defaults and replaces others.** A `skills` entry adds directories to the `skills/` scan; `commands` and `agents` entries replace the default scan, so listing one agent file hides the rest of `agents/` ([Add components to a plugin § Skills](https://code.claude.com/docs/en/plugins/components#skills), [§ Agents](https://code.claude.com/docs/en/plugins/components#agents)). An unknown top-level key is stripped with only a warning, as `hookz` shows above ([§ Unrecognized fields](https://code.claude.com/docs/en/plugins/manifest-reference#unrecognized-fields)).

**The name is the namespace.** Every component is addressed as `<plugin>:<name>`, so renaming the plugin renames every command its users type. The name takes no spaces, `@`, `:` or path separators; use kebab-case ([§ name](https://code.claude.com/docs/en/plugins/manifest-reference#name)).

**Write state to `${CLAUDE_PLUGIN_DATA}`, never under `${CLAUDE_PLUGIN_ROOT}`.** A marketplace install copies each version into its own cache directory, `cache/<marketplace>/<plugin>/<version>/`, so the root path changes on every update ([Plugin loading reference § Find plugins on disk](https://code.claude.com/docs/en/plugins/loading#find-plugins-on-disk)). The data directory is `~/.claude/plugins/data/<id>/`, kept across updates and, by default, deleted when the plugin's last installation is uninstalled ([§ Environment variables](https://code.claude.com/docs/en/plugins/manifest-reference#environment-variables)). After one session, `hello`'s `SessionEnd` hook had written its line there:

```
$ cat ~/.claude/plugins/data/hello-inline/log
ended
```

The id is `hello@inline`, a `--plugin-dir` load, with `@` replaced by `-`.

**The variables are filled into plugin files, not into Claude's shell.** Claude Code substitutes them in hook commands, MCP server configs and skill bodies, and exports them to hook and server processes. Commands Claude runs through its Bash tool do not have them in their environment ([§ Where each variable resolves](https://code.claude.com/docs/en/plugins/manifest-reference#where-each-variable-resolves)). A skill that runs a bundled script writes `${CLAUDE_PLUGIN_ROOT}` in its body, where it is replaced before Claude reads the text.

## In this repo

learning-curve ships as a plugin so that one install gives a project its skills and its `SessionEnd` capture hook. Every component sits at its default location, so the manifest is three metadata keys, and every component reaches the Python package through one command form built on `${CLAUDE_PLUGIN_ROOT}`.

### Map

| Piece | Code | Job |
|---|---|---|
| Manifest | `6c3f50b:.claude-plugin/plugin.json:L1-5` | `name`, `version`, `description`; no component keys. |
| Skills | `skills/<name>/SKILL.md` | Five skills: `learning-curve`, `code-lessons`, `drift`, `select`, `decision`. |
| Hook | `6c3f50b:hooks/hooks.json:L1-14` | One `SessionEnd` handler. |
| Marketplace | `6c3f50b:.claude-plugin/marketplace.json:L1-11` | Lists the repo itself as a plugin; see [Marketplaces](marketplaces.md). |
| Python package | `learning_curve/`, `6c3f50b:pyproject.toml:L1-11` | Not a component: Claude Code does not load it; skills and the hook run it. |

### Traced flow: how a skill reaches Python from any project

1. **Write.** The manifest names the plugin and nothing else (`6c3f50b:.claude-plugin/plugin.json:L1-5`):

   ```
   {
     "name": "learning-curve",
     "version": "0.1.0",
     "description": "Turns Claude Code sessions into concept notes, quizzes, and decision records."
   }
   ```

2. **Load.** Claude Code scans `skills/` and `hooks/hooks.json` at their default paths. `claude plugin validate .` on the repo, whose plugin files match `6c3f50b`, lists what it found (paths shortened):

   ```
   Provides:
     ❯ hooks: SessionEnd command "LOG=\"$HOME/.learning-curve/hook.log\"; ..."
     ❯ skills: learning-curve:code-lessons
     ❯ skills: learning-curve:decision
     ❯ skills: learning-curve:drift
     ❯ skills: learning-curve:learning-curve
     ❯ skills: learning-curve:select
   ...
   ✔ Validation passed with warnings
   ```

   The warnings are a missing `author` and a missing marketplace `description`.

3. **Locate.** Each skill body names one command form (`6c3f50b:skills/learning-curve/SKILL.md:L14`):

   ```
   uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>
   ```

   Claude Code replaces `${CLAUDE_PLUGIN_ROOT}` before Claude reads the body. The hook's command uses the same form (`6c3f50b:hooks/hooks.json:L8`), where Claude Code substitutes it too.

4. **Run.** `--project` makes `uv` use the plugin's own `pyproject.toml` and lock file, while the working directory stays the user's project (`6c3f50b:pyproject.toml:L1-7`). The user's project needs no Python setup. The build system makes the package importable that way (`6c3f50b:pyproject.toml:L9-11`).

5. **State.** The code writes outside the plugin directory: `.course/` in the user's project, and `~/.learning-curve/hook.log` from the hook command. Nothing it keeps lives under `${CLAUDE_PLUGIN_ROOT}`.

Notes: [A plugin ships hooks; a bare skill is instructions only](../../concepts/a-plugin-ships-hooks-a-bare-skill-is-instructions-only.md), [`uv run --project` needs the package importable](../../concepts/uv-run-project-needs-the-package-importable.md)

## Footnotes

- This repo's install loads in place: `claude plugin list` shows it `Read from: /…/learning-curve`, because the marketplace was added from a local path. Such a plugin loads its current source files at every session start, whatever its `version` says ([§ Versions and updates](https://code.claude.com/docs/en/plugins/loading#versions-and-updates)).
- `--plugin-dir` takes one plugin's root. Pointed at a marketplace root, it does not read `marketplace.json`, so plugins under `plugins/` do not load, with no error ([Create a plugin § --plugin-dir at a marketplace root](https://code.claude.com/docs/en/plugins/create#plugin-dir-at-a-marketplace-root-doesn’t-load-the-plugins-under-plugins/)).

## Sources

- [Plugins overview § Understand what a plugin is](https://code.claude.com/docs/en/plugins#understand-what-a-plugin-is), accessed 2026-12-27
- [Plugins overview § Decide whether you need a plugin](https://code.claude.com/docs/en/plugins#decide-whether-you-need-a-plugin), accessed 2026-12-27
- [Plugins overview § What an enabled plugin adds to your sessions](https://code.claude.com/docs/en/plugins#what-an-enabled-plugin-adds-to-your-sessions), accessed 2026-12-27
- [Plugin manifest reference § Standard layout](https://code.claude.com/docs/en/plugins/manifest-reference#standard-layout), accessed 2026-12-27
- [Plugin manifest reference § Fields](https://code.claude.com/docs/en/plugins/manifest-reference#fields), accessed 2026-12-27
- [Plugin manifest reference § Manifest file](https://code.claude.com/docs/en/plugins/manifest-reference#manifest-file), accessed 2026-12-27
- [Plugin manifest reference § Unrecognized fields](https://code.claude.com/docs/en/plugins/manifest-reference#unrecognized-fields), accessed 2026-12-27
- [Plugin manifest reference § name](https://code.claude.com/docs/en/plugins/manifest-reference#name), accessed 2026-12-27
- [Plugin manifest reference § Environment variables](https://code.claude.com/docs/en/plugins/manifest-reference#environment-variables), accessed 2026-12-27
- [Plugin manifest reference § Where each variable resolves](https://code.claude.com/docs/en/plugins/manifest-reference#where-each-variable-resolves), accessed 2026-12-27
- [Add components to a plugin § Skills](https://code.claude.com/docs/en/plugins/components#skills), accessed 2026-12-27
- [Add components to a plugin § Agents](https://code.claude.com/docs/en/plugins/components#agents), accessed 2026-12-27
- [Create a plugin § The plugin loads but its skills are missing](https://code.claude.com/docs/en/plugins/create#the-plugin-loads-but-its-skills-are-missing), accessed 2026-12-27
- [Create a plugin § --plugin-dir at a marketplace root doesn't load the plugins under plugins/](https://code.claude.com/docs/en/plugins/create#plugin-dir-at-a-marketplace-root-doesn’t-load-the-plugins-under-plugins/), accessed 2026-12-27
- [Plugin loading reference § Find plugins on disk](https://code.claude.com/docs/en/plugins/loading#find-plugins-on-disk), accessed 2026-12-27
- [Plugin loading reference § Versions and updates](https://code.claude.com/docs/en/plugins/loading#versions-and-updates), accessed 2026-12-27
