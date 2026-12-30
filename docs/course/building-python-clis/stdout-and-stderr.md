# stdout for data, stderr for errors

## The concept

A command prints both its result and its complaints. When the result feeds another program, that program must get only the result, while a person still sees the complaints.

### What the standard streams are

Every process starts with three open streams, numbered by *file descriptor*, the small integer the operating system uses for an open file: stdin (0) for input, stdout (1) for output and stderr (2) for messages ([Bash Reference Manual § Redirections](https://www.gnu.org/software/bash/manual/html_node/Redirections.html#Redirections)). They have four stages:

1. **Inherit.** A process gets its streams from whatever started it. From an interactive shell, all three are the terminal.
2. **Rewire.** Before the program runs, the shell can point each one elsewhere: `> file` and `| next` take stdout, `2> file` takes stderr, `< file` feeds stdin. The program does not choose and usually does not know.
3. **Write.** The program writes to a stream by number. In Python, `print()` writes to `sys.stdout` and `print(..., file=sys.stderr)` to `sys.stderr`; the interpreter's own error messages, tracebacks included, go to stderr ([sys § sys.stderr](https://docs.python.org/3.12/library/sys.html#sys.stderr)).
4. **Read.** Each consumer reads only the stream wired to it: the next program in a pipe reads stdout, a terminal shows whatever is still pointed at it.

So output that looks like one block on screen is two streams, and only one goes down a pipe:

```
$ python -c 'import sys; print("data"); print("oops", file=sys.stderr)' | wc -l
oops
       1
```

`wc` counted one line, `data`. `oops` went to stderr, which the pipe does not take, so it reached the terminal instead. A message written to stdout breaks the consumer:

```
$ python -c 'import json; print("warning: cache is cold"); print(json.dumps({"id": 7}))' | jq .id
jq: parse error: Invalid numeric literal at line 1, column 8
```

The same warning on stderr leaves the JSON clean, and the person still sees it:

```
$ python -c 'import json, sys; print("warning: cache is cold", file=sys.stderr); print(json.dumps({"id": 7}))' | jq .id
warning: cache is cold
7
```

**What `logging` already does.** `logging.warning(...)` with no setup first creates a `StreamHandler` ([logging § logging.basicConfig](https://docs.python.org/3.12/library/logging.html#logging.basicConfig)), and a `StreamHandler` writes to `sys.stderr` unless told otherwise ([logging.handlers § StreamHandler](https://docs.python.org/3.12/library/logging.handlers.html#logging.StreamHandler)). So a program that logs its messages and prints its result gets the split for free; `print` alone does not.

### Rules

**Data on stdout, messages on stderr.** Primary output and anything machine-readable go to stdout, "where piping sends things by default"; log messages and errors go to stderr, so they "are displayed to the user and not fed into the next command" ([Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics)).

**Make machine-readable output structured.** JSON "allows for more structure than plain text" ([Command Line Interface Guidelines § Output](https://clig.dev/#output)). `tool | jq .id` works only when stdout holds nothing but the JSON.

**Order redirections left to right.** The shell applies them in order, so `cmd > out.txt 2>&1` sends both streams to the file, while `cmd 2>&1 > out.txt` points stderr at the old stdout first and sends only stdout to the file ([Bash Reference Manual § Redirections](https://www.gnu.org/software/bash/manual/html_node/Redirections.html#Redirections)):

```
$ python -c 'import sys; print("data"); print("oops", file=sys.stderr)' 2>&1 > out.txt
oops
$ cat out.txt
data
```

**Expect the two streams to arrive out of order.** Python's stdout is line-buffered only on a terminal and block-buffered otherwise, while stderr is line-buffered in both cases ([sys § sys.stderr](https://docs.python.org/3.12/library/sys.html#sys.stderr)). Sent to one file, the message written second lands first:

```
$ python -c 'import sys; print("data"); print("oops", file=sys.stderr)' > both.txt 2>&1
$ cat both.txt
oops
data
```

`python -u` or `PYTHONUNBUFFERED` turns the buffering off; otherwise do not rely on the order across streams.

**Reading stdin waits for end of input.** `sys.stdin.read()` reads until end-of-file ([io § TextIOBase.read](https://docs.python.org/3.12/library/io.html#io.TextIOBase.read)). From a pipe or a file that comes at once; from a terminal, nothing comes until the user types Ctrl-D, so a command that reads stdin when no file was given looks hung. Read stdin only when the job needs input, and handle the jobs that need none first.

## In this repo

The commands have two kinds of reader, and the repo follows the guidelines' reason rather than their letter. A skill reads one stream and acts on the errors, so for it the errors are data and go on stdout as JSON; a person reading a hook log reads messages, so those go to stderr.

### Map

| Output | Stream | Code |
|---|---|---|
| Normalized payload, written paths, digests, file trees | stdout | `6c3f50b:learning_curve/validate.py:L54`, `6c3f50b:learning_curve/adr.py:L115` |
| Validation and write errors, as `{"errors": [...]}` | stdout | `fail` (`6c3f50b:learning_curve/errors.py:L10-13`) |
| `session-end` failure line | stderr | `6c3f50b:learning_curve/course.py:L238-243` |
| Payload input | the named file, else stdin | `load` (`6c3f50b:learning_curve/cli.py:L30`) |

### Traced flow: two readers, two choices

1. **Write, for the model.** A skill runs `validate --session s1 payload.json` and reads what comes back. Errors print on stdout (`6c3f50b:learning_curve/errors.py:L10-13`):

   ```
   def fail(errors: Errors) -> int:
       """Print `errors` as JSON and return exit code 1."""
       print(json.dumps({"errors": errors}, indent=2))
       return 1
   ```

   Decision: **validation errors print as JSON on stdout** ([ADR 0005](../../decisions/0005-validation-errors-print-as-json-on-stdout.md)). The reader is the model, which reads one stream, and the JSON body carries the error's type. The ADR names the cost: it breaks the stderr convention.

2. **Rewire and write, for a person.** No one reads `session-end` live. Its failure goes to stderr (`6c3f50b:learning_curve/course.py:L240-243`):

   ```
   print(
       f"{stamp} learning-curve: session-end failed: {type(e).__name__}: {e}",
       file=sys.stderr,
   )
   ```

   and the hook's `2>>"$LOG"` appends stderr to `~/.learning-curve/hook.log` (`6c3f50b:hooks/hooks.json:L8`). Here the convention holds.

3. **Read.** `load` reads the payload from the named file, or from stdin when none is given (`6c3f50b:learning_curve/cli.py:L30`). `validate --schema` needs no input, so it prints and returns before `load` runs (`6c3f50b:learning_curve/validate.py:L45-47`); run with nothing piped in, it would otherwise wait on the terminal.

Notes: [Reading stdin blocks until EOF](../../concepts/reading-stdin-blocks-until-eof.md), [A SessionEnd hook cannot show the user anything](../../concepts/a-sessionend-hook-cannot-show-the-user-anything.md), [Cap tool output at one model read, and say how to ask for less](../../concepts/cap-tool-output-at-one-model-read-and-say-how-to-ask-for-les.md)

## Footnotes

- Python's own errors (a traceback, an `argparse` usage message) still go to stderr; only the JSON errors from `fail` go to stdout.

## Sources

- [Bash Reference Manual § Redirections](https://www.gnu.org/software/bash/manual/html_node/Redirections.html#Redirections), accessed 2026-12-27
- [sys § sys.stderr](https://docs.python.org/3.12/library/sys.html#sys.stderr), accessed 2026-12-27
- [logging § logging.basicConfig](https://docs.python.org/3.12/library/logging.html#logging.basicConfig), accessed 2026-12-27
- [logging.handlers § StreamHandler](https://docs.python.org/3.12/library/logging.handlers.html#logging.StreamHandler), accessed 2026-12-27
- [Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics), accessed 2026-12-27
- [Command Line Interface Guidelines § Output](https://clig.dev/#output), accessed 2026-12-27
- [io § TextIOBase.read](https://docs.python.org/3.12/library/io.html#io.TextIOBase.read), accessed 2026-12-27
