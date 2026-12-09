---
title: "zsh does not word-split an unquoted variable"
kind: "debug"
category: "Building CLIs"
part: "tools"
importance: 1
rubric: {"usage": {"reason": "Context only: the dev's shell, not an entry point.", "grade": 0}, "gap_cost": {"reason": "Nothing runs and the error shows at once; a shell function fixes it.", "grade": 1}, "centrality": {"reason": "A detail of running commands from a shell.", "grade": 1}, "level": {"reason": "zsh does not word-split unquoted variables unlike bash; shell gotcha.", "grade": 1}}
session_ids: ["83c2eeb8-1d37-4c3f-be80-5d0dc6b33e3d"]
sources: [{"kind": "transcript", "ref": "83c2eeb8-1d37-4c3f-be80-5d0dc6b33e3d:L412"}, {"kind": "transcript", "ref": "83c2eeb8-1d37-4c3f-be80-5d0dc6b33e3d:L487-495"}]
tags: ["shell", "zsh"]
---

# zsh does not word-split an unquoted variable

## Explanation

`R="uv run -q --project . python -m learning_curve"; $R.validate f.json` fails in zsh with `command not found: uv run -q ...`: zsh keeps the expansion as one word (`SH_WORD_SPLIT` is off) and looks for a program with that whole name. Bash splits an unquoted expansion on `IFS`, so it runs there, but it also splits a path with a space, and quotes stored in a string are plain characters. Store the command in a function: `lc() { uv run ... "$@"; }`.

## Why it came up

The batch 2 write script failed under zsh, then a quiz on why bash would run it.

## Misconception

Thought it was about `$R` being an env variable usable only in bash; both shells expand it, and only bash then splits it.
