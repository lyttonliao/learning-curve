# Validation context

## The concept

A code citation can be well-formed and still point at nothing: the file is missing at that commit, or has fewer lines than cited. Checking it needs git, which the payload does not carry.

The caller passes `context=` to a validation method (`model_validate`, `validate_python`), and every validator in the pass, nested models included, reads it as `info.context` ([Validators § Validation context](https://docs.pydantic.dev/latest/concepts/validators/#validation-context)). The model still owns the rule; the caller supplies the state. Pydantic does not require a context, so each validator decides what a missing one means, and the usual choice is to skip:

```
@model_validator(mode="after")
def exists(self, info: ValidationInfo) -> Self:
    count = (info.context or {}).get("line_count")
    if count is None:
        return self
    ...

Ref.model_validate({"path": "a.py"})
```

```
Ref(path='a.py')
```

The citation passed, and nothing checked it. Leaving out the context did not raise an error; it turned the check off.

**A skip is an off switch, so the CLI must fail closed.** Every caller that loads a ref has to pass a context, and where it has no state to give, pass an empty one that rejects. `{"markers": {}}` is a key with no valid lines, so every transcript ref fails; a missing `markers` key would skip them all.

**The context reaches every nested model.** One `context=` on `TypeAdapter(list[Outer])` reached a validator on `Inner`, two levels down:

```
inner sees {'k': 1}
```

So the batch call sets the state once, and the `Source` validators inside each `Concept` read it.

**Only validation methods take a context.** `Model(...)` treats `context=` as a field, and a model that forbids extra keys rejects it:

```
ctor context -> extra_forbidden ('context',)
```

**A context can hold a function, so costly state is built only when needed.** A `line_count(sha, path)` callable runs git once per code ref; a payload with none never runs git.

In this repo, `notes` builds both halves and fails closed without `--session`: `markers = session_markers(args.root, args.session) if args.session else {"markers": {}}` (`6c3f50b:learning_curve/notes.py:L34`).

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Transcript check | `Source.check_ref_is_entry_marker` (`6c3f50b:learning_curve/models.py:L66-81`) | Reads `context["markers"]`: a ref's lines must be digest entries. |
| Code check | `Source.check_code_ref_exists` (`6c3f50b:learning_curve/models.py:L83-99`) | Reads `context["line_count"]`, a function: the file must exist at the commit, the lines inside it. |
| Context builders | `cli.session_markers` (`6c3f50b:learning_curve/cli.py:L41-55`), `code.code_context` (`6c3f50b:learning_curve/code.py:L67-80`) | Build each half from the transcript and git. |
| Callers | `notes.main` (`6c3f50b:learning_curve/notes.py:L32-36`), `validate.load_decision` (`6c3f50b:learning_curve/validate.py:L24-29`), `code.refs` (`6c3f50b:learning_curve/code.py:L162-174`) | Merge the halves they need and validate. |

### Traced flow: `notes --session s1`

1. `notes` builds the context from two sources (`6c3f50b:learning_curve/notes.py:L32-36`):

   ```
   # no --session: an empty marker set, so every transcript ref fails
   markers = session_markers(args.root, args.session) if args.session else {"markers": {}}
   context = {**code_context(args.root), **markers}
   concepts = load(TypeAdapter(list[Concept]), args.file, context=context)
   ```

   `session_markers` digests the session's transcript and keeps the line numbers where entries start. `code_context` closes over the repo root and returns `line_count`; git runs only when a validator calls it.

2. Each validator skips when its key is missing (`6c3f50b:learning_curve/models.py:L90-92`):

   ```
   line_count = (info.context or {}).get("line_count")
   if line_count is None or self.kind != "code":
       return self
   ```

3. Decision: **check citations through the validation context** ([ADR 0040](../../decisions/0040-check-citations-against-the-digest-through-pydantic-validati.md)). A separate check in the CLI would keep the model free of outside state. The context sends a bad citation down the same `ValidationError`, JSON, retry path as every other error. The cost it names: the check skips when no context is passed, so both validators' docstrings say every CLI that loads a ref must pass one.

4. `validate` closes the same gap another way: a transcript ref without `--session` is an error, not a skip (`6c3f50b:learning_curve/validate.py:L26-28`, [ADR 0058](../../decisions/0058-validate-and-adr-reject-a-transcript-ref-without-session.md)). `notes` passes the empty marker set instead ([ADR 0091](../../decisions/0091-make-session-optional-instead-of-adding-a-code-flag.md)).

## Footnotes

- `code refs`, which checks these course pages, calls `Source.model_validate` per ref with the same `code_context` (`6c3f50b:learning_curve/code.py:L162-174`).

## Sources

- [Validators § Validation context](https://docs.pydantic.dev/latest/concepts/validators/#validation-context), accessed 2026-12-25
