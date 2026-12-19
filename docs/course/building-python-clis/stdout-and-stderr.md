# stdout for data, stderr for errors

## The concept

A process has two output streams. The guidelines' rule: primary output, and anything machine-readable, goes to **stdout**, "where piping sends things by default"; log messages and errors go to **stderr**, so that in a pipeline they reach the user and are "not fed into the next command" ([Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics)). For structure, output JSON when asked (`--json`), since JSON carries more structure than plain text ([§ Output](https://clig.dev/#output)).

In Python, `print()` writes to `sys.stdout`, and `print(..., file=sys.stderr)` to `sys.stderr` ([sys § sys.stderr](https://docs.python.org/3.12/library/sys.html#sys.stderr)). A shell separates them with redirects: `2>>log` appends stderr to a file while stdout continues down the pipe.

The rule assumes a consumer that splits the streams. When the consumer reads one stream, and the errors are data it acts on, the split can cost more than it saves.

Example: `validate payload.json | jq .title`. On success stdout holds the normalized decision, and `jq` reads it. Errors on stderr would show on the terminal and give `jq` an empty input.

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
