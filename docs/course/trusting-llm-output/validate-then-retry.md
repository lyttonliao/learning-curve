# Validate, then retry

## The concept

Model output is untrusted input. Validate it at the boundary, before it touches storage, and when it fails, hand the errors back to the model as its next prompt. The loop is: generate, validate, on failure show the errors, regenerate, until it passes or a retry budget runs out.

Two properties make the loop work:

- **All errors at once.** Pydantic raises one `ValidationError` "regardless of the number of errors found", carrying every error and where it happened ([Pydantic Models § Error handling](https://docs.pydantic.dev/latest/concepts/models/#error-handling)). The model fixes them in one retry, not one per round trip.
- **Errors a reader can act on.** Each error has a location (`list_of_ints.2`), a type (`int_parsing`) and a message. A model given `loc` and `msg` knows which field to change.

The retry must fix the cause, not satisfy the check. A model told "ref L42 is not an entry in the digest" can either find the right line or invent a plausible one; only the first is a fix. The checks stop the bad write; the prompt has to forbid the bad fix.

Example: a payload with `"list_of_ints": ["1", 2, "bad"]` and `"a_float": "not a float"` fails with two errors, one per field, in one exception.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Loader | `cli.load` (`de2a08d:learning_curve/cli.py:L32-47`) | Read the file, parse JSON, validate; any failure becomes a `PayloadError` with an error list. |
| Error printer | `cli.fail` (`de2a08d:learning_curve/cli.py:L26-29`) | Print `{"errors": [...]}` on stdout, return exit code 1. |
| Retry rule | `de2a08d:skills/learning-curve/SKILL.md:L104` | Fix from the digest and rerun; drop a candidate that cannot pass honestly. |
| All-or-nothing | `notes.main` (`de2a08d:learning_curve/notes.py:L31-63`) | Every check runs before any write. |

### Traced flow: one bad concept payload

1. The model writes `.course/staged/<session_id>-concepts.json` and runs `notes --check --session <id> <file>` (`de2a08d:skills/learning-curve/SKILL.md:L102`).

2. `load` turns every kind of failure into the same shape (`de2a08d:learning_curve/cli.py:L38-47`):

   ```
   try:
       text = Path(file).read_text(encoding="utf-8") if file else sys.stdin.read()
       return adapter.validate_python(json.loads(text), context=context)
   except (OSError, UnicodeDecodeError) as e:
       raise PayloadError([{"type": "io_error", "loc": [], "msg": str(e)}]) from e
   except json.JSONDecodeError as e:
       raise PayloadError([{"type": "json_invalid", "loc": [], "msg": str(e)}]) from e
   except ValidationError as e:
       # Without context: `ctx` can hold exception objects that json.dumps rejects.
       raise PayloadError(e.errors(include_url=False, include_context=False)) from e
   ```

   An unreadable file, broken JSON and a schema error all arrive as a list of `{type, loc, msg}`, Pydantic's own error shape. Decision: **raise, don't return** ([ADR 0048](../../decisions/0048-load-raises-payloaderror-instead-of-returning-the-value-or-i.md)). Returning `T | Errors` broke once `T` became `list[Concept]`: a list of concepts and a list of errors are both lists.

3. `fail` prints the list on stdout, exit 1:

   ```
   {"errors": [{"type": "value_error", "loc": [0, "sources", 0],
                "msg": "Value error, ref '9b32ddf7-040f-498f-b40c-713ee06a51dd:L42': L42 is not an entry in the digest"}]}
   ```

   Decision: **errors as JSON on stdout** ([ADR 0005](../../decisions/0005-validation-errors-print-as-json-on-stdout.md)). The consumer is the model, which reads one stream; the body's `type` tells failures apart, so one exit code covers them all.

4. The skill's rule decides the retry (`de2a08d:skills/learning-curve/SKILL.md:L104`):

   ```
   On errors, fix the payload from the digest and rerun. If a candidate cannot pass without inventing something, drop it and tell the user why.
   ```

   The second sentence forbids passing the check by inventing something, the same rule the skill states for every candidate: never invent what the digest does not show (`de2a08d:skills/learning-curve/SKILL.md:L39`).

5. Only a payload where every concept passes gets written. `notes` runs validation, the session check and a dry run of every target path before the first write (`de2a08d:learning_curve/notes.py:L31-63`). Decision: **a pre-flight pass** ([ADR 0050](../../decisions/0050-a-pre-flight-pass-makes-a-notes-payload-all-or-nothing-not-a.md)): one bad concept writes no notes, so a retry never has to reason about half a batch on disk.

## Footnotes

- `include_context=False` drops `ctx`, which can hold exception objects `json.dumps` cannot serialize (`de2a08d:learning_curve/cli.py:L46-47`).
- `--check` is the same code path with the write skipped (`de2a08d:learning_curve/notes.py:L61-63`), so a passing check means the write will pass the same checks.

## Sources

- [Pydantic Models § Error handling](https://docs.pydantic.dev/latest/concepts/models/#error-handling), accessed 2026-12-18
