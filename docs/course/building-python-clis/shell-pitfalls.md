# How the shell runs a command line

## The concept

A command that works typed one way fails typed another, and the cause is rarely the program. The program never sees the line you typed; it sees what the shell made of it.

### What the shell does to a line

A shell is a program that reads a command line, turns it into a program to run and a list of words to give it, and runs it. It works in five stages, always in this order ([Bash Reference Manual § Shell Operation](https://www.gnu.org/software/bash/manual/html_node/Shell-Operation.html#Shell-Operation)):

1. **Split.** The line is broken into words at unquoted spaces. Quotes keep a phrase one word.
2. **Expand.** Each word is rewritten: `$NAME` becomes the variable's value, `$(cmd)` becomes cmd's output, and `*.md` becomes the matching file names.
3. **Redirect.** `> file`, `>> file` and `< file` are opened and removed from the word list, so the program never sees them.
4. **Run.** The first word names the program; the shell finds it on `PATH` and starts it with the rest of the words as its arguments. Together they are the program's *argv*: argument 0 is the name, the rest follow in order ([Bash Reference Manual § Command Search and Execution](https://www.gnu.org/software/bash/manual/html_node/Command-Search-and-Execution.html#Command-Search-and-Execution)).
5. **Status.** When the program ends, the shell stores its *exit status*, a number from 0 to 255 that the program ends with, in `$?`. Zero means success ([Bash Reference Manual § Exit Status](https://www.gnu.org/software/bash/manual/html_node/Exit-Status.html#Exit-Status)).

A program that prints its own arguments, `args.py` (`print(sys.argv[1:])`), shows what arrives:

```
$ NAME="big world"; ./args.py "hello $NAME" *.md > out.txt; echo "exit $?"
exit 0
$ cat out.txt
['hello big world', 'notes.md', 'todo.md']
```

The quotes kept `hello $NAME` one word, the variable expanded inside it, `*.md` became two file names, and `> out.txt` never reached the program. The same line with a typo in the name fails at stage 4, before any program runs:

```
$ ./arg.py "hello $NAME"; echo "exit $?"
zsh: no such file or directory: ./arg.py
exit 127
```

127 is the shell's own status for "not found"; the program never existed to choose one.

**What a list of arguments does not do.** `subprocess.run(["./args.py", "hello $NAME", "*.md"])` starts the program with exactly those strings and prints `['hello $NAME', '*.md']`. No shell ran, so nothing was split, expanded or redirected. That is why a program that starts another program passes a list (see [Calling subprocesses](calling-subprocesses.md)), and why the stages below matter only where a shell reads the line.

### Rules

**Keep a command in an array or a function, never a string.** bash splits an unquoted `$VAR` into words; zsh does not ([zsh § Parameter Expansion](https://zsh.sourceforge.io/Doc/Release/Expansion.html#Parameter-Expansion)). A command kept in a string runs in bash and fails in zsh:

```
$ R="./args.py one two"; $R
zsh: no such file or directory: ./args.py one two
$ R=(./args.py one two); $R
['one', 'two']
```

zsh looked for a program named `./args.py one two`. An array keeps the words apart in both shells; so does a function.

**Brace a variable that text follows.** zsh reads a letter after `$VAR:` as a *modifier*, an edit to the value: `:l` lowercases, `:h` keeps the folder, `:t` the file name ([zsh § Modifiers](https://zsh.sourceforge.io/Doc/Release/Expansion.html#Modifiers)). A Docker image tag hits one by accident:

```
$ IMG=app; echo $IMG:latest
appatest
$ echo ${IMG}:latest
app:latest
```

zsh read `:l` as "lowercase", so the colon and the `l` vanished. Braces end the variable's name.

**`>` empties the file before the program runs.** Opening an existing file for `>` truncates it to zero bytes ([Bash Reference Manual § Redirecting Output](https://www.gnu.org/software/bash/manual/html_node/Redirections.html#Redirecting-Output)), and that happens before stage 4, whether or not the program then works:

```
$ echo '{"keep": 1}' > schema.json
$ python3 -c 'raise SystemExit("boom")' > schema.json
boom
$ wc -c < schema.json
       0
```

To regenerate a file you care about, write to a temporary file and move it into place once the command succeeds.

**A `NAME=value` prefix reaches that one program, under that exact name.** An assignment before a command is added to that command's environment only, for as long as it runs ([Bash Reference Manual § Environment](https://www.gnu.org/software/bash/manual/html_node/Environment.html#Environment)):

```
$ GREETING=hi sh -c 'echo "child sees: $GREETING"'
child sees: hi
$ sh -c 'echo "after: ${GREETING:-unset}"'
after: unset
```

A misspelled name, or a value written without its `$`, fails the same way: silently, with the child reading nothing or literal text.

**`$?` holds the last command only.** `$?` is the status of the most recent command ([Bash Reference Manual § Special Parameters](https://www.gnu.org/software/bash/manual/html_node/Special-Parameters.html#index-_0024_003f)). A `$(…)` on the same line runs before `echo`, and a pipe reports its last command ([Bash Reference Manual § Pipelines](https://www.gnu.org/software/bash/manual/html_node/Pipelines.html#Pipelines)):

```
$ nosuchcmd; echo "$(date -u +%Y) exit=$?"
2026 exit=0
$ nosuchcmd; rc=$?; echo "$(date -u +%Y) exit=$rc"
2026 exit=127
$ false | tail -1; echo "exit $?"
exit 0
```

Save `rc=$?` on the line right after the command. For a pipe, `set -o pipefail` makes the pipe fail when any command in it does.

## In this repo

The repo's commands are typed by shells it does not control: a hook command in `hooks/hooks.json`, a gate, and Claude's Bash tool, which runs in the user's shell, here zsh. Its convention is to write every expansion as `"${NAME}"`, with the `$`, the braces and the quotes, and to save `rc=$?` right after the command it describes.

### Map

| Stage | Where it bit, or where the fix lives |
|---|---|
| Split | Commands kept in a string variable, in a zsh session |
| Expand | Code refs built as `$SHA:path` lost characters to zsh modifiers; `code refs` treats every token ending in a line number as a ref and validates it, so a mangled one fails loudly (`6c3f50b:learning_curve/code.py:L152-174`) |
| Redirect | `validate --schema > schemas/decision.schema.json` crashed on a typo in `models.py` and left the committed schema empty |
| Run | An early hook prefix, `PYTHON="{CLAUDE_PLUGIN_ROOT}"`, set a name nothing reads, without the `$`; it needed `PYTHONPATH="${CLAUDE_PLUGIN_ROOT}"`, until a build system made the prefix unneeded ([ADR 0034](../../decisions/0034-add-a-build-system-instead-of-the-pythonpath-prefix.md)) |
| Status | The hook's `rc=$?` (`6c3f50b:hooks/hooks.json:L8`); any gate piped to `tail` or `grep` |

### Traced flow: the `SessionEnd` hook's log line

The hook command, one step per line (`6c3f50b:hooks/hooks.json:L8`):

```
LOG="$HOME/.learning-curve/hook.log"; mkdir -p "$HOME/.learning-curve" && {
  echo "$(date -u +%FT%TZ) [$$] started" >> "$LOG";
  uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.course session-end 2>>"$LOG";
  rc=$?;
  echo "$(date -u +%FT%TZ) [$$] finished exit=$rc" >> "$LOG";
}
```

1. **Expand.** `"${CLAUDE_PLUGIN_ROOT}"` has the `$`, the braces and the quotes, so the path expands as one word in any shell.
2. **Redirect.** `>>` appends, so a new session never empties the last one's log. `2>>"$LOG"` sends `uv run`'s stderr to the log.
3. **Run.** `uv run` runs with no pipe after it, so the shell's status is its own.
4. **Status.** `rc=$?` comes right after `uv run`, before the next line's `$(date)` can replace `$?`. The last line writes `rc`, so if `uv` is missing the log says `exit=127`, which Python's own `except` could never log, since Python never started.

Notes: [A pipe hides the exit code of the command before it](../../concepts/a-pipe-hides-the-exit-code-of-the-command-before-it.md), [A `>` redirect empties the file before the command runs](../../concepts/a-redirect-empties-the-file-before-the-command-runs.md), [zsh does not word-split an unquoted variable](../../concepts/zsh-does-not-word-split-an-unquoted-variable.md), [An env var prefix needs the exact variable name and a `$`, or it silently does nothing](../../concepts/an-env-var-prefix-only-works-with-the-right-name-and-a.md), [Read `$?` before running anything else](../../concepts/read-before-running-anything-else.md)

## Footnotes

- `pipestatus` is zsh's array of every command's status in the last pipe, indexed from 1; bash's `PIPESTATUS` is indexed from 0.
- Examples ran in zsh; bash prints `bash: ./arg.py: No such file or directory` for the same typo, with the same 127.

## Sources

- [Bash Reference Manual § Shell Operation](https://www.gnu.org/software/bash/manual/html_node/Shell-Operation.html#Shell-Operation), accessed 2026-12-27
- [Bash Reference Manual § Command Search and Execution](https://www.gnu.org/software/bash/manual/html_node/Command-Search-and-Execution.html#Command-Search-and-Execution), accessed 2026-12-27
- [Bash Reference Manual § Exit Status](https://www.gnu.org/software/bash/manual/html_node/Exit-Status.html#Exit-Status), accessed 2026-12-27
- [Bash Reference Manual § Redirecting Output](https://www.gnu.org/software/bash/manual/html_node/Redirections.html#Redirecting-Output), accessed 2026-12-27
- [Bash Reference Manual § Environment](https://www.gnu.org/software/bash/manual/html_node/Environment.html#Environment), accessed 2026-12-27
- [Bash Reference Manual § Special Parameters](https://www.gnu.org/software/bash/manual/html_node/Special-Parameters.html#index-_0024_003f), accessed 2026-12-27
- [Bash Reference Manual § Pipelines](https://www.gnu.org/software/bash/manual/html_node/Pipelines.html#Pipelines), accessed 2026-12-24
- [zsh § Parameter Expansion](https://zsh.sourceforge.io/Doc/Release/Expansion.html#Parameter-Expansion), accessed 2026-12-27
- [zsh § Modifiers](https://zsh.sourceforge.io/Doc/Release/Expansion.html#Modifiers), accessed 2026-12-27
