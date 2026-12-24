# stdout for data, stderr for errors

## The concept

A command prints both its result and its complaints. When its output feeds another program, that program must get only the result, while a person still sees the complaints.

Every process has two output streams: *stdout* (file descriptor 1) and *stderr* (file descriptor 2). A terminal shows both, mixed. A pipe `|` or a `>` redirect takes stdout only; `2>` takes stderr. So output that looks like one block on screen is two streams, and only one goes down the pipe:

```
$ python -c 'import sys; print("data"); print("oops", file=sys.stderr)' | wc -l
oops
       1
```

`wc` counted one line, `data`. `oops` went to stderr, which the pipe skipped, so it reached the terminal instead. The rules below decide which stream each kind of output belongs on.

**Data on stdout, messages on stderr.** Primary output and anything machine-readable go to stdout, "where piping sends things by default"; log messages and errors go to stderr, so they reach the user and are "not fed into the next command" ([Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics)). In Python, `print()` writes to `sys.stdout` and `print(..., file=sys.stderr)` to `sys.stderr` ([sys § sys.stderr](https://docs.python.org/3.12/library/sys.html#sys.stderr)).

**Machine-readable output is structured.** Output JSON when a program will read it: it carries more structure than plain text ([Command Line Interface Guidelines § Output](https://clig.dev/#output)). `validate payload.json | jq .title` works because stdout holds nothing but the JSON.

**The rule assumes a reader that splits the streams.** When the reader takes one stream and acts on the errors, as a model does when it fixes a payload, errors on stderr cost more than they save. Then the errors are data, and they go on stdout.

## In this repo

### Map

| Output | Stream | Code |
|---|---|---|
| Normalized payload, written paths, digests, file trees | stdout | `de2a08d:learning_curve/validate.py:L53`, `de2a08d:learning_curve/adr.py:L114` |
| Validation and write errors, as `{"errors": [...]}` | stdout | `cli.fail` (`de2a08d:learning_curve/cli.py:L26-29`) |
| `session-end` failure line | stderr | `de2a08d:learning_curve/course.py:L223-228` |

### Traced flow: two consumers, two choices

1. **The model.** A skill runs `validate --session s1 payload.json` and reads what comes back. Errors print on stdout (`de2a08d:learning_curve/cli.py:L26-29`):

   ```
   def fail(errors: Errors) -> int:
       """Print `errors` as JSON and return exit code 1."""
       print(json.dumps({"errors": errors}, indent=2))
       return 1
   ```

   Decision: **validation errors print as JSON on stdout** ([ADR 0005](../../decisions/0005-validation-errors-print-as-json-on-stdout.md)). The consumer is the model, which reads one stream; the JSON body carries the error type. The ADR names the cost: it breaks the stderr convention.

2. **The hook log.** No one reads the `session-end` output live. Its failure goes to stderr (`de2a08d:learning_curve/course.py:L225-228`):

   ```
   print(
       f"{stamp} learning-curve: session-end failed: {type(e).__name__}: {e}",
       file=sys.stderr,
   )
   ```

   and the hook's `2>>"$LOG"` appends stderr to `~/.learning-curve/hook.log` (`de2a08d:hooks/hooks.json:L8`). Here the convention holds: the failure line goes to stderr, and the hook appends it to a log.

Read together, the two cases follow the guidelines' reason rather than their letter: a validation error is something the skill acts on, so it goes to stdout ([ADR 0005](../../decisions/0005-validation-errors-print-as-json-on-stdout.md)); the hook's failure line is for a person, so it goes to stderr.

## Footnotes

- Python's own errors (a traceback, an `argparse` usage message) still go to stderr; only the JSON errors from `cli.fail` go to stdout. `session-end` formats its own failure line and writes it to stderr.

## Sources

- [Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics), accessed 2026-12-18
- [Command Line Interface Guidelines § Output](https://clig.dev/#output), accessed 2026-12-18
- [sys § sys.stderr](https://docs.python.org/3.12/library/sys.html#sys.stderr), accessed 2026-12-18
