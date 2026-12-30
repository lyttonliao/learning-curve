# Marketplaces

## The concept

A plugin on your disk helps only you, and only in sessions you start with `--plugin-dir`. Teammates need a way to find it, install it by name once, and receive updates without copying directories.

### What a marketplace is

A marketplace is a catalog, not a hosted store: a directory or repository with a `.claude-plugin/marketplace.json` file that lists plugins and where to fetch each one ([Plugins overview § Get plugins from a marketplace](https://code.claude.com/docs/en/plugins#get-plugins-from-a-marketplace)). Its life has four stages:

1. **List.** `marketplace.json` needs a `name`, an `owner` and a `plugins` array. Each entry needs a `name`, the id users install by, and a `source`, where Claude Code fetches the plugin: a path inside the marketplace, a GitHub repository, a subdirectory of another repository, a URL, an archive or an npm package ([Create a marketplace § Create a marketplace](https://code.claude.com/docs/en/plugins/create-marketplace#create-a-marketplace), [§ Choose a plugin source](https://code.claude.com/docs/en/plugins/create-marketplace#choose-a-plugin-source)).
2. **Add.** `claude plugin marketplace add <path or owner/repo>` records the marketplace in the user's settings and fetches it to disk ([Plugin loading reference § Check which stage a plugin reached](https://code.claude.com/docs/en/plugins/loading#check-which-stage-a-plugin-reached)).
3. **Install.** `claude plugin install <entry>@<marketplace>` puts the plugin on disk and enables it at a scope: user (every project on this machine), project (everyone in the repository, through the committed `.claude/settings.json`) or local (you, in this repository) ([Plugins overview § Understand install scopes](https://code.claude.com/docs/en/plugins#understand-install-scopes)).
4. **Load and update.** Every later session loads the enabled plugin at startup. An update replaces the installed copy only when the plugin's computed version changes ([Plugin loading reference § Versions and updates](https://code.claude.com/docs/en/plugins/loading#versions-and-updates)).

A marketplace `team-tools` that lists `hello` from a folder inside it:

```
team-tools/
├── .claude-plugin/marketplace.json
└── plugins-hello/                  the hello plugin
```

```
{
  "name": "team-tools",
  "owner": {"name": "Example"},
  "plugins": [
    {"name": "hello", "source": "./plugins-hello", "description": "Greets and guards"}
  ]
}
```

`claude plugin validate` checks the catalog and each entry:

```
$ claude plugin validate ./team-tools
Validating marketplace manifest: /…/team-tools/.claude-plugin/marketplace.json
⚠ Found 1 warning:
  ❯ description: No marketplace description provided. Adding a description helps users understand what this marketplace offers
...
✔ Validation passed with warnings
```

The same entry with its `source` written from the wrong directory, as `../hello`, fails:

```
✘ Found 2 errors:
  ❯ plugins[0].source: Path contains "..": ../hello. Plugin source paths are resolved relative to the marketplace root (the directory containing .claude-plugin/), not relative to marketplace.json. Use "./hello" instead of "../hello".
  ❯ plugins.0.source: Invalid string: must start with "./"
✘ Validation failed
```

The next steps change the user's settings, so they were not run here. They are `claude plugin marketplace add ./team-tools`, then `claude plugin install hello@team-tools`, after which `claude plugin list` shows `hello@team-tools` as enabled ([§ Create a marketplace](https://code.claude.com/docs/en/plugins/create-marketplace#create-a-marketplace)).

**What `--plugin-dir` does not do.** `claude --plugin-dir ./hello` loads the plugin from its folder for one session, which suits developing it ([Create a plugin § Develop without a marketplace](https://code.claude.com/docs/en/plugins/create#develop-without-a-marketplace)). `claude plugin list` files it under "Session-only plugins" as `hello@inline`. A session started or resumed without the flag has none of its skills or hooks. An install is recorded in settings, so every later session loads it.

### Rules

**A relative `source` starts at the marketplace root, with `./`.** The root is the directory that contains `.claude-plugin/`, not `.claude-plugin/` itself, so a path never needs `..`. A path to a directory that does not exist passes validation and fails only at install, with `Source path does not exist: <path>` ([§ Write relative paths from the marketplace root](https://code.claude.com/docs/en/plugins/create-marketplace#write-relative-paths-from-the-marketplace-root)).

**Keep the entry name and the manifest name the same.** The entry name is the install id and the key written to the user's settings; the manifest name is the prefix on the plugin's skills. When they differ, installing by the manifest name fails with `Plugin "<manifest-name>" not found in marketplace "<marketplace>"` ([§ Keep the entry name and the manifest name the same](https://code.claude.com/docs/en/plugins/create-marketplace#keep-the-entry-name-and-the-manifest-name-the-same)).

**A pinned `version` holds users back until you change it.** Claude Code takes the version from the manifest first, then from the marketplace entry, then from the source, such as the commit SHA of a git source. A manifest that pins `"version": "1.0.0"` keeps every user on the cached copy, however many commits follow. Leave `version` out of both to let users track commits ([§ How Claude Code computes the version](https://code.claude.com/docs/en/plugins/loading#how-claude-code-computes-the-version)).

**Project scope enables, it does not install.** A plugin enabled in the committed `.claude/settings.json` still has to be installed on each collaborator's machine ([Plugins overview § Understand install scopes](https://code.claude.com/docs/en/plugins#understand-install-scopes)).

## In this repo

The repo is its own marketplace: one `marketplace.json` beside `plugin.json` lists the repo root as its only plugin. Users clone it and install from the clone.

### Map

| Piece | Code | Job |
|---|---|---|
| Catalog | `6c3f50b:.claude-plugin/marketplace.json:L1-11` | Marketplace `learning-curve`, one entry. |
| Entry | `6c3f50b:.claude-plugin/marketplace.json:L5-9` | `name` matches the manifest's; `source` is `./`, the repo root. |
| Install steps | `6c3f50b:README.md:L18-26` | Clone, add the marketplace, install, restart. |

### Traced flow: from clone to every session

1. **List.** The entry's `source` is `./`, so the marketplace root and the plugin root are the same directory (`6c3f50b:.claude-plugin/marketplace.json:L5-9`):

   ```
   {
     "name": "learning-curve",
     "source": "./",
     "description": "Turns Claude Code sessions into concept notes, quizzes, and decision records."
   }
   ```

   Its `name` equals the manifest's (`6c3f50b:.claude-plugin/plugin.json:L2`), so the install id `learning-curve@learning-curve` and the skill prefix `learning-curve:` agree.

2. **Add and install.** From a clone, the README's commands (`6c3f50b:README.md:L18-26`):

   ```
   claude plugin marketplace add ./learning-curve
   claude plugin install learning-curve@learning-curve
   ```

   The marketplace is added from a local path, so the plugin loads in place: `claude plugin list` shows it `Read from: /…/learning-curve`. Edits to the clone take effect at the next session start, without a version bump ([Plugin loading reference § In-place and copied plugins](https://code.claude.com/docs/en/plugins/loading#in-place-and-copied-plugins)).

3. **Load.** Every session now loads the plugin, and with it the `SessionEnd` hook. The README warns that `claude --plugin-dir <clone>` also loads it, but only for that one run, so a session started or resumed without the flag is not captured (`6c3f50b:README.md:L26`).

   Decision: **rely on the installed plugin's hook** ([ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md)). While the plugin was not installed, no session was captured, so ADR 0074 copied the hook into a gitignored local settings file ([ADR 0074](../../decisions/0074-restore-the-sessionend-hook-in-settings-local-json-instead-o.md)). Once the plugin was installed, both hooks fired at every session end and 3 of 18 sessions were queued twice; the local copy was removed. Capture now depends on the plugin staying installed and enabled.

Notes: [`--plugin-dir` loads a plugin for one run; a marketplace installs it](../../concepts/plugin-dir-loads-a-plugin-for-one-run-a-marketplace-installs.md)

## Footnotes

- `claude plugin validate .` on the repo passes with warnings: no marketplace `description`, and no `author` in the plugin's manifest.

## Sources

- [Plugins overview § Get plugins from a marketplace](https://code.claude.com/docs/en/plugins#get-plugins-from-a-marketplace), accessed 2026-12-27
- [Plugins overview § Understand install scopes](https://code.claude.com/docs/en/plugins#understand-install-scopes), accessed 2026-12-27
- [Create a marketplace § Create a marketplace](https://code.claude.com/docs/en/plugins/create-marketplace#create-a-marketplace), accessed 2026-12-27
- [Create a marketplace § Choose a plugin source](https://code.claude.com/docs/en/plugins/create-marketplace#choose-a-plugin-source), accessed 2026-12-27
- [Create a marketplace § Write relative paths from the marketplace root](https://code.claude.com/docs/en/plugins/create-marketplace#write-relative-paths-from-the-marketplace-root), accessed 2026-12-27
- [Create a marketplace § Keep the entry name and the manifest name the same](https://code.claude.com/docs/en/plugins/create-marketplace#keep-the-entry-name-and-the-manifest-name-the-same), accessed 2026-12-27
- [Plugin loading reference § Check which stage a plugin reached](https://code.claude.com/docs/en/plugins/loading#check-which-stage-a-plugin-reached), accessed 2026-12-27
- [Plugin loading reference § Versions and updates](https://code.claude.com/docs/en/plugins/loading#versions-and-updates), accessed 2026-12-27
- [Plugin loading reference § How Claude Code computes the version](https://code.claude.com/docs/en/plugins/loading#how-claude-code-computes-the-version), accessed 2026-12-27
- [Plugin loading reference § In-place and copied plugins](https://code.claude.com/docs/en/plugins/loading#in-place-and-copied-plugins), accessed 2026-12-27
- [Create a plugin § Develop without a marketplace](https://code.claude.com/docs/en/plugins/create#develop-without-a-marketplace), accessed 2026-12-27
