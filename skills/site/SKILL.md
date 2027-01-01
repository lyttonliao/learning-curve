---
name: site
description: Build the user's course as a local website and serve it. Use when the user asks to see, open, build, serve or preview their course site.
disable-model-invocation: true
allowed-tools: Bash(uv run *), Bash(uvx *)
---

# Serve the course site

The site is built from `.lc-course/docs/` by Zensical and holds only the sections the user checked. Everything it writes stays in `.lc-course/`, which is gitignored. The user installs nothing: `uvx` fetches the pinned Zensical into uv's cache on first use.

Run every plugin command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## 1. Write the config

Run `course site`. It writes `.lc-course/mkdocs.yml` with a nav of the checked sections in reading order, copies the theme into `.lc-course/docs/`, writes the ADR table, and points the site root at the first page.

- If it fails with `config.json missing` or `has no valid level`, ask the user their level (`beginner`, `mid` or `senior`), run `course init --level <level>`, then rerun `course site`.
- If it fails on `sections.txt` or a missing chapter title, show the error and stop: that is a course edit, not a site problem.

## 2. Serve

Run this in the background, so the server outlives the command:

    uvx zensical==0.1.8 serve -f .lc-course/mkdocs.yml -a 127.0.0.1:8000

Give the user `http://127.0.0.1:8000/`. If the port is taken, rerun with `-a 127.0.0.1:8001`. Always bind `127.0.0.1`: the site holds the user's notes and ADRs.

A local server is required: opened as a file, the page cannot load its search index.

## 3. Changes

The server rebuilds when a page changes. After the user changes their selection with `/select`, rerun `course site`; the server picks up the new nav.
