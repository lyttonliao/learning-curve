# Validate, then retry

## The concept

A model's reply fails validation now and then: a key renamed, a value of the wrong type, a citation that points nowhere. Dropping the reply throws away good work; patching it in code hides that the model misread its input. The third option is to tell the model what failed and let it try again.

### What the loop is

Validate-then-retry treats model output as untrusted input: it is checked at the boundary, before anything is stored, and a failure becomes the model's next prompt. It has five stages:

1. **Generate.** The model writes a reply to the prompt.
2. **Validate.** Code checks the reply against the schema and the rules, and collects every fault, not just the first. Pydantic raises one `ValidationError` for the whole input, each error with a `loc` (the path to the value) and a `msg` ([Models § Error handling](https://docs.pydantic.dev/latest/concepts/models/#error-handling)); see [Models and types](../data-validation-with-pydantic/models-and-types.md).
3. **Feed back.** The errors go back to the model as the next message. In Claude's tool use this is built in: when a call is invalid, send a `tool_result` with `is_error: true`, and Claude "might then call the tool again" ([Handle tool calls § Handling errors with is_error](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls#handling-errors-with-is-error)).
4. **Regenerate.** The model writes a new reply that addresses the errors, and the loop returns to stage 2.
5. **Accept or give up.** A reply that passes is used; when a retry budget runs out, the loop stops with an error instead of storing anything.

A loop that extracts a contact, with a stand-in for the model (the replies are illustrative; no API was called):

```
def extract(prompt: str, budget: int = 3) -> Contact:
    for attempt in range(1, budget + 1):
        text = generate(prompt)                      # stage 1 or 4
        try:
            return Contact.model_validate_json(text)  # stages 2 and 5
        except ValidationError as e:
            errors = [{"loc": err["loc"], "msg": err["msg"]} for err in e.errors()]
            prompt = f"Your JSON failed validation. Fix every error and resend:\n{json.dumps(errors)}"  # stage 3
    raise RuntimeError(f"no valid reply in {budget} attempts")
```

The first reply is `{"name": "John Smith", "mail": "john@example.com", "demo_requested": "next Tuesday"}`. Validation collects all three faults into one prompt, and the second reply passes:

```
attempt 1: 3 errors
Your JSON failed validation. Fix every error and resend:
[{"loc": ["email"], "msg": "Field required"}, {"loc": ["demo_requested"], "msg": "Input should be a valid boolean, unable to interpret input"}, {"loc": ["mail"], "msg": "Extra inputs are not permitted"}]
Contact(name='John Smith', email='john@example.com', demo_requested=True)
```

A model that keeps sending `{"mail": ...}` uses up the budget, and nothing is returned:

```
attempt 1: 1 errors
attempt 2: 1 errors
RuntimeError: no valid reply in 2 attempts
```

**What a network retry does not do.** A retry with backoff, for a timeout or an HTTP 529, resends the same request and hopes the server has recovered. This loop changes the request: each attempt carries the errors of the last one. Resent unchanged, the prompt that produced a bad reply says nothing about what to change.

### Rules

**Collect every error in one pass, so one retry can fix them all.** A validator that stops at the first fault costs one round trip per fault. Above, three faults came back in one message, and one retry fixed all three.

**Write errors the model can act on.** The docs say to replace generic errors such as `"failed"` with "what went wrong and what Claude should try next" ([Handle tool calls § Handling errors with is_error](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls#handling-errors-with-is-error)). `{"loc": ["email"], "msg": "Field required"}` names the field and the fault; `"invalid input"` names neither, so the model guesses.

**Bound the loop.** The same docs say to "limit how many retries your loop allows". A reply that cannot pass, because the input lacks what the schema demands, fails every time; without a budget, the loop runs until something else stops it.

**Reject a slip; do not patch it.** When a fault is easy to fix in code, such as a reversed line range `30-12`, the temptation is to swap it and move on. A silent fix hides that the model misread its input, and the rest of the reply may be wrong in the same way. Rejecting it sends the fault back through the same loop, and the model fixes its own reply.

**The retry must fix the cause, not satisfy the check.** A model told "line 42 is not an entry in the document" can find the right line, or invent one that passes. Only the first is a fix. The validator stops a bad write; only the prompt can forbid a bad fix, so say what to do when the reply cannot pass honestly: drop that item, and report why.

## In this repo

Every CLI that takes a payload from a skill is the validate stage, and the skill's prompt holds the feed-back and regenerate stages. One convention ties them: every failure, of any kind, is printed as one JSON list of `{type, loc, msg}` on stdout with exit code 1 (`6c3f50b:learning_curve/errors.py:L6-13`).

### Map

| Piece | Code | Job |
|---|---|---|
| Validate | `load` (`6c3f50b:learning_curve/cli.py:L23-38`) | Read the file, parse JSON, validate; any failure raises `PayloadError` with an error list. |
| Error out | `fail` (`6c3f50b:learning_curve/errors.py:L10-13`) | Print `{"errors": [...]}` on stdout, return exit code 1. |
| Feed back, regenerate | `6c3f50b:skills/learning-curve/SKILL.md:L104` | Fix the payload from the digest and rerun; drop a candidate that cannot pass honestly. |
| Accept | `notes.main` (`6c3f50b:learning_curve/notes.py:L32-64`) | Every check runs before any write. |

### Traced flow: one bad concept payload through `notes --check`

1. **Generate.** The model writes `.course/staged/<session_id>-concepts.json` and runs `notes --check --session <session_id> <file>` (`6c3f50b:skills/learning-curve/SKILL.md:L102`).

2. **Validate.** `load` turns every kind of failure into the same shape (`6c3f50b:learning_curve/cli.py:L29-38`):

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

   An unreadable file, broken JSON and a schema error all arrive as a list in Pydantic's own error shape. Decision: **raise, don't return** ([ADR 0048](../../decisions/0048-load-raises-payloaderror-instead-of-returning-the-value-or-i.md)). Returning `T | Errors` broke once `T` became `list[Concept]`: a list of concepts and a list of errors are both lists.

3. **Feed back.** `notes` passes the list to `fail` (`6c3f50b:learning_curve/notes.py:L37-38`), which prints it on stdout (`6c3f50b:learning_curve/errors.py:L10-13`):

   ```
   {"errors": [{"type": "value_error", "loc": [0, "sources", 0],
                "msg": "Value error, ref '9b32ddf7-040f-498f-b40c-713ee06a51dd:L42': L42 is not an entry in the digest"}]}
   ```

   Decision: **errors as JSON on stdout** ([ADR 0005](../../decisions/0005-validation-errors-print-as-json-on-stdout.md)). The reader is the model, which reads one stream; the `type` in each error tells failures apart, so one exit code covers them all.

4. **Regenerate.** The skill's rule decides the retry (`6c3f50b:skills/learning-curve/SKILL.md:L104`):

   ```
   On errors, fix the payload from the digest and rerun. If a candidate cannot pass without inventing something, drop it and tell the user why.
   ```

   The second sentence is the "fix the cause" rule, and matches the rule the skill sets for every candidate: never invent what the digest does not show (`6c3f50b:skills/learning-curve/SKILL.md:L39`). Slips are rejected, not patched: a reversed range fails ([ADR 0008](../../decisions/0008-reject-reversed-transcript-line-ranges.md), `6c3f50b:learning_curve/models.py:L62-63`), and so does a concept whose `session_ids` lack `--session` (`6c3f50b:learning_curve/notes.py:L40-46`), rather than having the session appended ([ADR 0049](../../decisions/0049-notes-rejects-a-concept-whose-session-ids-lack-session.md)).

5. **Accept.** Only a payload whose every concept passes is written. `notes` runs validation, the session check and a dry run of every target path before the first write (`6c3f50b:learning_curve/notes.py:L32-64`). Decision: **a pre-flight pass** ([ADR 0050](../../decisions/0050-a-pre-flight-pass-makes-a-notes-payload-all-or-nothing-not-a.md)): one bad concept writes no notes, so a retry never reasons about half a batch on disk. See [All-or-nothing batches](../safe-file-writes/all-or-nothing-batches.md).

An id is the slip that is easiest to miss, because a wrong one still looks right. The `select` skill acts on notes by slug, and a slug typed from memory may be stale or invented, so the skill takes slugs only from the latest `course list` output (`6c3f50b:skills/select/SKILL.md:L35`). The CLI rejects the whole call if any slug is unknown and saves nothing (`6c3f50b:learning_curve/course.py:L100-102`), so a bad id costs one re-list and retry, never a change applied to half the picks.

Notes: [Return validation errors as JSON so Claude can fix the field](../../concepts/return-validation-errors-as-json-so-claude-can-fix-the-field.md), [`include_context=False` keeps Pydantic errors JSON-serializable](../../concepts/include-context-false-keeps-pydantic-errors-json-serializabl.md), [A union field's error `loc` names the failing branch](../../concepts/a-union-field-s-error-loc-names-the-failing-branch.md), [Each list item validates on its own, and every item's errors are collected](../../concepts/each-list-item-validates-on-its-own-and-every-item-s-errors.md), [Take ids from the latest tool output, never from the model's memory](../../concepts/take-ids-from-the-latest-tool-output-never-from-the-model-s.md)

## Footnotes

- `include_context=False` drops `ctx`, which can hold exception objects `json.dumps` cannot serialize (`6c3f50b:learning_curve/cli.py:L36-38`).
- `--check` is the same code path with the write skipped (`6c3f50b:learning_curve/notes.py:L62-64`), so a passing check means the write will pass the same checks.
- The skill sets no retry count; the drop rule is what ends a loop that cannot pass honestly (`6c3f50b:skills/learning-curve/SKILL.md:L104`).

## Sources

- [Pydantic Models § Error handling](https://docs.pydantic.dev/latest/concepts/models/#error-handling), accessed 2026-12-27
- [Handle tool calls § Handling errors with is_error](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls#handling-errors-with-is-error), accessed 2026-12-27
