# How the shell runs a command line

## The concept

A CLI's exit code and output reach its caller through a shell: the hook command, the gate, Claude's Bash tool. A command that works when typed one way can fail typed another way, and the cause is rarely the program. It is what the shell did to the line first.

When you press Enter, the shell does not hand your line to a program as typed. It works through it in order: it splits the line into words, expands each word (`$VAR` and `$(…)` become their values), opens the files named by `>` or `<`, and only then starts the program. When the program exits, the shell stores its *exit status*, a number the program ends with, in `$?` ([Bash Reference Manual § Shell Operation](https://www.gnu.org/software/bash/manual/html_node/Shell-Operation.html#Shell-Operation)). The program never sees the line you typed, only the result:

```
$ echo $PWD/*.md
/…/sh/notes.md /…/sh/todo.md
```

`echo` received two file paths, not `$PWD/*.md`. The shell expanded the variable, then the `*`, before `echo` started. Each surprise below is one of these steps doing something you did not expect.

**Split: zsh does not split a variable into words.** bash splits an unquoted `$VAR` on spaces; zsh keeps it one word ([zsh § Parameter Expansion](https://zsh.sourceforge.io/Doc/Release/Expansion.html#Parameter-Expansion)). A command kept in a string runs in bash and fails in zsh:

```
$ R="echo one two"; $R
zsh: command not found: echo one two
$ R=(echo one two); $R
one two
```

zsh looked for a program named `echo one two`. An array keeps the words apart in both shells; so does a function.

**Expand: zsh reads `:` after `$VAR` as an edit.** zsh lets a letter after `$VAR:` change the value, a *modifier*: `:l` lowercases, `:h` keeps the folder, `:t` the file name ([zsh § Modifiers](https://zsh.sourceforge.io/Doc/Release/Expansion.html#Modifiers)). A citation built from a SHA variable hits one by accident:

```
$ SHA=6c3f50b; echo $SHA:learning_curve/code.py
6c3f50bearning_curve/code.py
$ echo ${SHA}:learning_curve/code.py
6c3f50b:learning_curve/code.py
```

zsh read `:l` as "lowercase", so the colon and the `l` vanished. Braces end the variable name, so `${SHA}:path` is safe. `code refs` rejects such a mangled citation: it finds every token ending in a line number and validates each (`6c3f50b:learning_curve/code.py:L152-174`).

**Redirect: `>` empties the file before the program runs.** The shell opens the target of `>` in the redirect step, and opening an existing file for `>` truncates it to zero bytes ([Bash Reference Manual § Redirecting Output](https://www.gnu.org/software/bash/manual/html_node/Redirections.html#Redirecting-Output)). The program starts after that, and it may fail:

```
$ echo '{"keep": 1}' > schema.json
$ python3 -c 'raise SystemExit("boom")' > schema.json
boom
$ wc -c < schema.json
       0
```

This emptied the committed schema once: `validate --schema > schemas/decision.schema.json` crashed on a typo in `models.py`. Write to a temp file and move it into place, or regenerate only once the command works.

**Run: a `NAME=value` prefix goes to that program only.** An assignment before a command is added to that command's environment for as long as it runs, and to nothing else ([Bash Reference Manual § Environment](https://www.gnu.org/software/bash/manual/html_node/Environment.html#Environment)). The child reads it only under the exact name, and only if the shell expanded it:

```
$ GREETING=hi sh -c 'echo "child sees: $GREETING"'
child sees: hi
$ GRETING=hi sh -c 'echo "child sees: ${GREETING:-unset}"'
child sees: unset
$ GREETING="{HOME}" sh -c 'echo "child sees: $GREETING"'
child sees: {HOME}
```

An early hook command had both slips: `PYTHON="{CLAUDE_PLUGIN_ROOT}" uv run …`. Nothing reads `PYTHON`, and without the `$` the value was literal text, so the import fix did nothing. It needed `PYTHONPATH="${CLAUDE_PLUGIN_ROOT}"`, until a build system made the prefix unneeded.

**Status: `$?` holds the last command only.** `$?` is the exit status of the most recent command ([Bash Reference Manual § Special Parameters](https://www.gnu.org/software/bash/manual/html_node/Special-Parameters.html#index-_0024_003f)), and two things count as "most recent" that you might not expect. A `$(…)` on the same line runs before the `echo`, and a pipe reports its last command ([Bash Reference Manual § Pipelines](https://www.gnu.org/software/bash/manual/html_node/Pipelines.html#Pipelines)):

```
$ nosuchcmd; echo "$(date -u +%Y) exit=$?"
2026 exit=0
$ nosuchcmd; rc=$?; echo "$(date -u +%Y) exit=$rc"
2026 exit=127
$ false | tail -1; echo "exit $?"
exit 0
```

Save `rc=$?` on the line right after the command. For a pipe, zsh keeps every command's status in `pipestatus` (bash: `PIPESTATUS`), and `set -o pipefail` makes the pipe fail when any command does. So `uv run pytest -q | tail -1` reports 0 even when tests fail.

## In this repo

### Map

| Step | Where it bit, or where the fix lives |
|---|---|
| Split | Commands kept in a string variable, in a zsh session |
| Expand | Code refs built as `$SHA:path`; caught by `code refs` (`6c3f50b:learning_curve/code.py:L152-174`) |
| Redirect | Regenerating `schemas/decision.schema.json` with `>` |
| Run | The hook's dropped `PYTHONPATH` prefix |
| Status | The hook's `rc=$?` (`6c3f50b:hooks/hooks.json:L8`); any gate piped to `tail` or `grep` |

### Traced flow: the `SessionEnd` hook's log line

The hook command, split one step per line (`6c3f50b:hooks/hooks.json:L8`):

```
LOG="$HOME/.learning-curve/hook.log"; mkdir -p "$HOME/.learning-curve" && {
  echo "$(date -u +%FT%TZ) [$$] started" >> "$LOG";
  uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.course session-end 2>>"$LOG";
  rc=$?;
  echo "$(date -u +%FT%TZ) [$$] finished exit=$rc" >> "$LOG";
}
```

1. `>>` appends, so a new session never empties the log of the last one.
2. `uv run` runs with no pipe, so `$?` is its own exit status. `2>>"$LOG"` sends its stderr to the log, and the shell still sees its exit code.
3. `rc=$?` comes right after `uv run`, before the `$(date)` on the next line can replace `$?`.
4. The last line writes `rc`. If `uv` is missing, the log says `exit=127`, which Python's own `except` could never log, since Python never started.
5. `"${CLAUDE_PLUGIN_ROOT}"` has the `$`, the braces and the quotes, so the path expands in one piece in any shell.

## Footnotes

- Claude's Bash tool runs commands in the user's shell, here zsh, so the word-split and modifier pitfalls apply to the commands a model writes too, not only to hand-typed ones.
- `pipestatus` is zsh's array, indexed from 1; bash's `PIPESTATUS` is indexed from 0.

## Sources

- [Bash Reference Manual § Shell Operation](https://www.gnu.org/software/bash/manual/html_node/Shell-Operation.html#Shell-Operation), accessed 2026-12-24
- [Bash Reference Manual § Pipelines](https://www.gnu.org/software/bash/manual/html_node/Pipelines.html#Pipelines), accessed 2026-12-24
- [Bash Reference Manual § Redirecting Output](https://www.gnu.org/software/bash/manual/html_node/Redirections.html#Redirecting-Output), accessed 2026-12-24
- [Bash Reference Manual § Special Parameters](https://www.gnu.org/software/bash/manual/html_node/Special-Parameters.html#index-_0024_003f), accessed 2026-12-24
- [Bash Reference Manual § Environment](https://www.gnu.org/software/bash/manual/html_node/Environment.html#Environment), accessed 2026-12-24
- [zsh § Parameter Expansion](https://zsh.sourceforge.io/Doc/Release/Expansion.html#Parameter-Expansion), accessed 2026-12-24
- [zsh § Modifiers](https://zsh.sourceforge.io/Doc/Release/Expansion.html#Modifiers), accessed 2026-12-24
