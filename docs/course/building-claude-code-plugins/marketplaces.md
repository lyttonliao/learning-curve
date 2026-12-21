# Marketplaces

## The concept

A marketplace is how a plugin reaches users. It is a directory with a `.claude-plugin/marketplace.json` file, plus the plugins it lists ([Create a marketplace § Create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces#create-a-marketplace)). The file needs a `name`, an `owner` and a `plugins` array; each entry needs a `name` and a `source`, where Claude Code fetches the plugin from ([§ Add plugin entries](https://code.claude.com/docs/en/plugin-marketplaces#add-plugin-entries)).

The loop a user goes through, from the docs' walkthrough:

```
claude plugin marketplace add ./my-marketplace
claude plugin install my-first-plugin@my-marketplace
claude plugin list
```

The install id is the entry's `name`, an `@`, and the marketplace's name. Once installed, the plugin's skills run with its name as a prefix, as in `/my-first-plugin:hello`.

This repo is its own marketplace: `.claude-plugin/marketplace.json` lists one plugin whose `source` is `./`, the repo root. ADR 0074 copied the `SessionEnd` hook into local settings while the plugin was not yet installed; once it was, the copy was removed ([ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md)).

## Sources

- [Create a marketplace § Create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces#create-a-marketplace), accessed 2026-12-18
- [Create a marketplace § Add plugin entries](https://code.claude.com/docs/en/plugin-marketplaces#add-plugin-entries), accessed 2026-12-18
