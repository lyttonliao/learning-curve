# Validation context

## The concept

A validator sees only the data it is validating. Some rules need more: a stopword list, the set of valid ids, whether a file exists. Pydantic lets the caller pass a `context` object to the validation methods, and validators read it as `info.context` ([Validators § Validation context](https://docs.pydantic.dev/latest/concepts/validators/#validation-context)):

```
Model.model_validate(data, context={'stopwords': ['this', 'is', 'an']})
```

The model still owns the rule; the caller supplies the state. Two catches from the docs and its examples: a context cannot be passed when instantiating with `Model(...)`, only through the validation methods, and a validator must handle `info.context` being `None`.

That second catch is a design choice. A validator that returns early without a context makes the check **optional**: convenient for tests and for code that has no state to give, but a caller who forgets the context gets no error and no check.

Example: the docs' `remove_stopwords` validator leaves the text as it is when no context is passed, and strips the stopwords when one is.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Transcript check | `Source.check_ref_is_entry_marker` (`de2a08d:learning_curve/models.py:L66-81`) | Reads `context["markers"]`: a ref's lines must be digest entries. |
| Code check | `Source.check_code_ref_exists` (`de2a08d:learning_curve/models.py:L83-99`) | Reads `context["line_count"]`, a function: the file must exist at the commit, the lines inside it. |
| Context builders | `cli.session_markers` (`de2a08d:learning_curve/cli.py:L50-64`), `code.code_context` (`de2a08d:learning_curve/code.py:L31-38`) | Build each half from the transcript and git. |
| Callers | `notes.main` (`de2a08d:learning_curve/notes.py:L31-35`), `validate.load_decision` (`de2a08d:learning_curve/validate.py:L23-24`) | Merge both halves and validate. |

### Traced flow: `notes --session s1`

1. `notes` builds the context from two sources (`de2a08d:learning_curve/notes.py:L32-35`):

   ```
   # no --session: an empty marker set, so every transcript ref fails
   markers = session_markers(args.root, args.session) if args.session else {"markers": {}}
   context = {**code_context(args.root), **markers}
   concepts = load(TypeAdapter(list[Concept]), args.file, context=context)
   ```

   `session_markers` digests the session's transcript and keeps the line numbers where entries start. `code_context` closes over the repo root and returns a `line_count(sha, path)` function. git runs only when a validator calls it, once per code ref.

2. Each validator skips when its key is missing (`de2a08d:learning_curve/models.py:L90-92`):

   ```
   line_count = (info.context or {}).get("line_count")
   if line_count is None or self.kind != "code":
       return self
   ```

3. Without `--session`, `notes` passes `{"markers": {}}`, not nothing. An empty set means every transcript ref fails, where a missing key would mean none is checked. The comment on line 32 states the intent, and [ADR 0091](../../decisions/0091-make-session-optional-instead-of-adding-a-code-flag.md) records the decision.

   Decision: **check transcript citations through the validation context**; the code-ref check follows the same pattern ([ADR 0040](../../decisions/0040-check-citations-against-the-digest-through-pydantic-validati.md)). A separate check in the CLI would keep the model free of outside state. The context sends a bad citation down the same `ValidationError`, JSON, retry path as every other error. The tradeoff it names: the check silently skips when no context is passed, so the docstrings of both validators say every CLI that loads a ref must pass one.

## Footnotes

- `code refs` checks openings like this one with the same validator: it builds `code_context` and calls `Source.model_validate` per ref (`de2a08d:learning_curve/code.py:L81-90`).

## Sources

- [Validators § Validation context](https://docs.pydantic.dev/latest/concepts/validators/#validation-context), accessed 2026-12-18
