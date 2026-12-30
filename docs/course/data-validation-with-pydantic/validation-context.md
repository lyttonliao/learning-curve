# Validation context

## The concept

Some checks need state the data does not carry. A citation `app.py` line 90 is well-formed, but whether `app.py` has 90 lines is known only to the file system; whether a user id exists is known only to the database. Importing that state into the model ties every validation to I/O; checking it in the caller afterwards splits the errors across two mechanisms.

### What a validation context is

A validation context is an object the caller passes to one validation call, which every validator in that call can read ([Validators § Validation context](https://docs.pydantic.dev/latest/concepts/validators/#validation-context)). The model keeps the rule; the caller supplies the state. Its life follows one call to the [validate stage](models-and-types.md):

1. **Pass.** The caller builds the state and passes `context=` to a validation method: `model_validate`, `model_validate_json`, or a `TypeAdapter`'s `validate_python`.
2. **Carry.** Pydantic hands the same object to every validator in the pass, nested models included, as `info.context` on the `ValidationInfo` argument ([Validators § Validation info](https://docs.pydantic.dev/latest/concepts/validators/#validation-info)).
3. **Read.** Each validator takes what it needs from the context, and decides for itself what a missing context means; Pydantic does not require one.
4. **End.** The call returns; the instance holds only its fields. A later validation needs the context passed again.

A validator that reads the context declares an `info: ValidationInfo` parameter. Here the context carries a function that counts a file's lines, `None` for a missing file:

```
class Ref(BaseModel):
    path: str
    line: int

    @model_validator(mode="after")
    def line_exists(self, info: ValidationInfo) -> Self:
        count = (info.context or {}).get("line_count")
        if count is None:
            return self
        n = count(self.path)
        if n is None:
            raise ValueError(f"{self.path} does not exist")
        if self.line > n:
            raise ValueError(f"{self.path} has only {n} lines")
        return self

class Note(BaseModel):
    refs: list[Ref]

files = {"app.py": 40}
Note.model_validate(data, context={"line_count": files.get})
```

With `data` citing `app.py` line 12, `app.py` line 90 and `gone.py` line 3, the first ref passes and the other two fail in one list:

```
{'type': 'value_error', 'loc': ('refs', 1), 'msg': 'Value error, app.py has only 40 lines'}
{'type': 'value_error', 'loc': ('refs', 2), 'msg': 'Value error, gone.py does not exist'}
```

**What a check in the caller does not do.** Validate first, then loop over the refs and raise on a missing file: a payload with a bad `line` and a missing file fails validation on `line` alone, and only the next attempt reaches the loop, which raises a bare `ValueError: gone.py does not exist` with no `loc`. Through the context, the same payload returns both faults in one `ValidationError`: `int_parsing` at `('refs', 0, 'line')` and `value_error` at `('refs', 1)`.

### Rules

**Only validation methods take a context.** The docs say a context cannot be given when calling `Model(...)` directly. The constructor treats `context=` as a field, and a model that forbids extra keys rejects it:

```
{'type': 'extra_forbidden', 'loc': ('context',), 'msg': 'Extra inputs are not permitted'}
```

**The context reaches every nested model.** One `context=` on `TypeAdapter(list[Note])` reached `Ref`'s validator two levels down, with errors at `(0, 'refs', 1)` and `(0, 'refs', 2)`. Set the state once, at the outermost call.

**A skip without a context is an off switch, so the boundary must fail closed.** The same `data` validated with no context:

```
Note(refs=[Ref(path='app.py', line=12), Ref(path='app.py', line=90), Ref(path='gone.py', line=3)])
```

Every ref passed, and nothing checked them. Skipping lets unit tests validate a model without the outside state, but then every caller at a trust boundary must pass a context; where it has no state to give, it passes state that rejects (an empty set of valid values) or refuses the input itself.

**A context can carry a function, so costly state is built only when needed.** A `line_count(path)` callable runs once per ref the payload cites; validating `{"refs": []}` with the same context called it zero times.

## In this repo

The repo checks citations, a transcript ref's lines and a code ref's file and lines, through the validation context. Its convention: each validator skips when its key is missing, and every CLI that loads a ref passes a context, as both validators' docstrings require (`6c3f50b:learning_curve/models.py:L70-71`, `6c3f50b:learning_curve/models.py:L87-88`).

### Map

| Piece | Code | Job |
|---|---|---|
| Transcript check | `Source.check_ref_is_entry_marker` (`6c3f50b:learning_curve/models.py:L66-81`) | Reads `context["markers"]`: a ref's lines must be digest entries. |
| Code check | `Source.check_code_ref_exists` (`6c3f50b:learning_curve/models.py:L83-99`) | Reads `context["line_count"]`, a function: the file must exist at the commit, the lines inside it. |
| Context builders | `cli.session_markers` (`6c3f50b:learning_curve/cli.py:L41-55`), `code.code_context` (`6c3f50b:learning_curve/code.py:L67-80`) | Build each half from the transcript and git. |
| Callers | `notes.main` (`6c3f50b:learning_curve/notes.py:L32-36`), `validate.load_decision` (`6c3f50b:learning_curve/validate.py:L24-29`), `code.refs` (`6c3f50b:learning_curve/code.py:L162-174`) | Merge the halves they need and validate. |

### Traced flow: `notes --session s1`

1. **Pass.** `notes` builds the context from two sources and passes it to the batch call (`6c3f50b:learning_curve/notes.py:L32-36`):

   ```
   # no --session: an empty marker set, so every transcript ref fails
   markers = session_markers(args.root, args.session) if args.session else {"markers": {}}
   context = {**code_context(args.root), **markers}
   concepts = load(TypeAdapter(list[Concept]), args.file, context=context)
   ```

   `session_markers` digests the session's transcript and keeps the line numbers where entries start. `code_context` closes over the repo root and returns `line_count`; git runs only when a validator calls it, and the repo is checked on the first code ref, not up front (`6c3f50b:learning_curve/code.py:L67-80`). Without `--session`, `notes` fails closed: `{"markers": {}}` is a key with no valid lines, so every transcript ref fails, where a missing `markers` key would skip them all.

2. **Carry.** `load` hands the context to `validate_python` (`6c3f50b:learning_curve/cli.py:L31`), and it reaches the `Source` validators inside each `Concept`.

3. **Read.** Each validator skips when its key is missing or the ref is another kind (`6c3f50b:learning_curve/models.py:L90-92`):

   ```
   line_count = (info.context or {}).get("line_count")
   if line_count is None or self.kind != "code":
       return self
   ```

   Decision: **check citations through the validation context** ([ADR 0040](../../decisions/0040-check-citations-against-the-digest-through-pydantic-validati.md)). A separate check in the CLI would keep the model free of outside state. The context sends a bad citation down the same `ValidationError`, JSON, retry path as every other error. The cost it names: the check skips when no context is passed, so both validators' docstrings say every CLI that loads a ref must pass one.

4. **Fail closed elsewhere.** `validate` closes the same gap another way: a transcript ref without `--session` is an error, not a skip (`6c3f50b:learning_curve/validate.py:L26-28`, [ADR 0058](../../decisions/0058-validate-and-adr-reject-a-transcript-ref-without-session.md)). `notes` passes the empty marker set instead ([ADR 0091](../../decisions/0091-make-session-optional-instead-of-adding-a-code-flag.md)).

Notes: [Validation context passes outside state to a validator](../../concepts/validation-context-passes-outside-state-to-a-validator.md), [Pass a lookup function in the validation context, not the data](../../concepts/pass-a-lookup-function-in-the-validation-context-not-the-dat.md), [A check that skips without context must be refused at the CLI](../../concepts/a-check-that-skips-without-context-must-fail-closed-at-the-c.md)

## Footnotes

- `code refs`, which checks these course pages, calls `Source.model_validate` per ref with the same `code_context` (`6c3f50b:learning_curve/code.py:L162-174`).
- `line_count` turns a missing git into a `ValueError` so it joins the error list (`6c3f50b:learning_curve/code.py:L75-76`); see [Field vs model validators](field-vs-model-validators.md) for which exceptions Pydantic catches.

## Sources

- [Validators § Validation context](https://docs.pydantic.dev/latest/concepts/validators/#validation-context), accessed 2026-12-27
- [Validators § Validation info](https://docs.pydantic.dev/latest/concepts/validators/#validation-info), accessed 2026-12-27
