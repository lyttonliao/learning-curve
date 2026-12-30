# Field vs model validators

## The concept

Some rules are not about a value's type. "`chosen` must be one of `options`" or "`end` comes after `start`" can be broken by a payload whose every field has the right type, and no constraint on one field can see another field.

### What a validator is

A validator is a function you attach to a model that Pydantic calls inside the [validate stage](models-and-types.md). It receives a value and returns it, possibly changed, or raises to report a fault ([Validators](https://docs.pydantic.dev/latest/concepts/validators/#_top)). It has a scope and a mode:

- A **field validator** receives one field's value; a **model validator** receives the whole model ([Validators § Field validators](https://docs.pydantic.dev/latest/concepts/validators/#field-validators), [§ Model validators](https://docs.pydantic.dev/latest/concepts/validators/#model-validators)).
- An **after** validator runs on the value Pydantic has already type-checked; a **before** validator runs on the raw input, which the docs warn "could be any arbitrary object". (Plain and wrap modes, which replace or surround Pydantic's own check, are rarely needed.)

One model's pass runs them in four stages:

1. **Before model validators** see the raw input, such as the dict.
2. **Each field**, in definition order: its before validators, then the type check and constraints, then its after validators. A fault in one field does not stop the others; every field's faults are collected.
3. **After model validators**, only if every field passed: the instance is built, and they run on it in definition order. The first one that raises ends the chain.
4. **Result.** The instance, or one `ValidationError` with every fault collected so far.

A field validator is written with `@field_validator("chosen", mode="before")` on a classmethod, or as `Annotated[str, AfterValidator(fn)]` on the type. A model validator is `@model_validator(mode="after")` on an instance method that returns `self`:

```
class Order(BaseModel):
    count: int
    options: list[Annotated[str, AfterValidator(not_blank)]]
    chosen: str

    @field_validator("chosen", mode="before")
    @classmethod
    def lower(cls, v):
        return v.lower() if isinstance(v, str) else v

    @model_validator(mode="after")
    def check_chosen(self) -> Self:
        if self.chosen not in self.options:
            raise ValueError(f"chosen {self.chosen!r} is not in options")
        return self
```

`{"count": 1, "options": ["pg", "sqlite"], "chosen": "PG"}` returns `Order(count=1, options=['pg', 'sqlite'], chosen='pg')`: the before validator lowered `"PG"`, and the model validator found it. A payload that breaks three rules:

```
Order.model_validate({"count": "two", "options": ["pg", " "], "chosen": "mysql"})
```

```
{'type': 'int_parsing', 'loc': ('count',), 'msg': 'Input should be a valid integer, unable to parse string as an integer', ...}
{'type': 'value_error', 'loc': ('options', 1), 'msg': 'Value error, must not be blank', ...}
```

Both field faults are listed. The third, `chosen`, is not: with a field invalid there was no instance, so stage 3 never ran. Fix the fields, and the next attempt reports it:

```
{'type': 'value_error', 'loc': (), 'msg': "Value error, chosen 'mysql' is not in options", ...}
```

**What `__post_init__` does not do.** A dataclass with the same check in `__post_init__` accepts `count="two"` without complaint and raises the bare `ValueError: chosen 'mysql' is not in options`: one fault, no `loc`, and no list for a caller to report.

### Rules

**A rule across fields goes in an after model validator.** It sees typed values, so it needs no defensive checks on its input. The price is the round trip above: its faults appear only once every field passes.

**A model validator's error has an empty `loc`.** The fault belongs to the model, not a field: `'loc': ()`. A test or a retry that looks for a field name finds none, so put the field names in the message, and match on `msg`.

**Only `ValueError`, `AssertionError` and `PydanticCustomError` become validation errors.** Pydantic catches those and adds them to the list ([Validators § Raising validation errors](https://docs.pydantic.dev/latest/concepts/validators/#raising-validation-errors)); anything else escapes the pass as itself. A model validator that opens a missing file:

```
RAISED FileNotFoundError [Errno 2] No such file or directory: '/nope/x'
```

No `ValidationError`, so no error list: the caller crashes. Catch the helper's exception and raise `ValueError`. Prefer `raise ValueError` to `assert`, which `python -O` removes.

**A one-value rule that repeats belongs on the type.** `Name = Annotated[str, AfterValidator(not_blank)]` carries its check wherever the name is used ([Validators § Using the annotated pattern](https://docs.pydantic.dev/latest/concepts/validators/#using-the-annotated-pattern)), and each use fails on its own. For `items: list[Item]` where `Item` has `name: Name`, three items with two blank names give two errors from one call, at `('items', 0, 'name')` and `('items', 2, 'name')`.

**The first raise ends one model's chain.** With `count: 5` and two options, a second validator `check_count` would also fail, but `check_chosen`, defined first, raised and `check_count` never ran. So one model reports at most one cross-field fault per attempt, and a later validator may rely on an earlier one having passed.

## In this repo

Every rule the repo writes in code is an after model validator; single-field rules are all types and constraints, such as `NonEmpty` and `Slug` (see [Models and types](models-and-types.md)). The convention is one validator per rule.

### Map

| Validator | Code | Rule |
|---|---|---|
| `Source.check_ref_matches_kind` | `6c3f50b:learning_curve/models.py:L55-64` | `ref` fits the pattern for `kind`; a line range is not reversed. |
| `Source.check_ref_is_entry_marker` | `6c3f50b:learning_curve/models.py:L66-81` | A transcript ref starts an entry (needs [validation context](validation-context.md)). |
| `Source.check_code_ref_exists` | `6c3f50b:learning_curve/models.py:L83-99` | A code ref's file and line exist (needs validation context). |
| `Source.check_accessed_only_for_doc` | `6c3f50b:learning_curve/models.py:L101-106` | `accessed` is set for a doc source, and only for one. |
| `Decision.check_valid_chosen` | `6c3f50b:learning_curve/models.py:L122-127` | `chosen` names an option. |
| `Decision.check_upgrade_trigger` | `6c3f50b:learning_curve/models.py:L129-134` | A provisional decision has an upgrade trigger. |
| `Decision.check_unique_option_names` | `6c3f50b:learning_curve/models.py:L136-142` | Option names are unique. |
| `Concept.check_refs_cite_own_sessions` | `6c3f50b:learning_curve/models.py:L195-205` | Transcript refs name a session in `session_ids`. |
| `code_context.line_count` | `6c3f50b:learning_curve/code.py:L74-78` | Turns a missing git into a `ValueError`, so it reaches the error list. |

Most read two fields, such as `ref` against `kind`. The unique-option-names rule reads one field and is still a model validator ([ADR 0009](../../decisions/0009-reject-duplicate-option-names.md)).

### Traced flow: a decision whose `chosen` is not an option

1. **Each field.** `validate` loads the payload (`6c3f50b:learning_curve/validate.py:L25`); every field has the right type, and the nested `Source` passes its own validators.
2. **After model validators.** `Decision`'s run in definition order. `check_valid_chosen` (`6c3f50b:learning_curve/models.py:L122-127`) raises `ValueError(f"chosen {self.chosen!r} is not a valid option")`, with the field name in the message.
3. **The chain ends.** `check_upgrade_trigger` and `check_unique_option_names` do not run. Decision: **one validator per rule** ([ADR 0003](../../decisions/0003-one-model-validator-per-cross-field-rule.md)). One collecting validator would report every violation in one pass; separate methods are each easy to find and test. The cost: a payload breaking two rules shows one error per attempt, which the retry loop absorbs.
4. **Result.** The error reaches the model as `{"type": "value_error", "loc": [], "msg": "Value error, chosen 'SQLite' is not a valid option"}`. The tests match such errors on `msg`, because `loc` is empty (`6c3f50b:tests/test_models.py:L100-105`).

`check_unique_option_names` exists because of `check_valid_chosen`: with two options of the same name, "`chosen` names one" becomes ambiguous ([ADR 0009](../../decisions/0009-reject-duplicate-option-names.md)).

Notes: [Cross-field rules need a model validator](../../concepts/cross-field-rules-need-a-model-validator.md), [`after` validators get typed fields; `before` gets raw input](../../concepts/after-validators-get-typed-fields-before-gets-raw-input.md), [A model validator's error has no field `loc`](../../concepts/a-model-validator-s-error-has-no-field-loc.md), [Pydantic turns only `ValueError` and `AssertionError` into validation errors](../../concepts/pydantic-turns-only-valueerror-and-assertionerror-into-valid.md), [Pydantic's `pattern` searches, so anchor it](../../concepts/pydantic-s-pattern-searches-so-anchor-it.md)

## Footnotes

- `check_ref_is_entry_marker` splits `ref` on `":L"` without checking the format, because `check_ref_matches_kind`, defined above it, already rejected a malformed ref (`6c3f50b:learning_curve/models.py:L76`).
- `check_refs_cite_own_sessions` catches a ref from the wrong session, not a line that does not exist; that check needs outside state (see [Validation context](validation-context.md)).
- A field validator can read fields defined before it through `info.data`, an alternative to a model validator for some cross-field rules ([Validators § Validation data](https://docs.pydantic.dev/latest/concepts/validators/#validation-data)). The repo does not use it.

## Sources

- [Validators](https://docs.pydantic.dev/latest/concepts/validators/#_top), accessed 2026-12-27
- [Validators § Field validators](https://docs.pydantic.dev/latest/concepts/validators/#field-validators), accessed 2026-12-27
- [Validators § Model validators](https://docs.pydantic.dev/latest/concepts/validators/#model-validators), accessed 2026-12-27
- [Validators § Raising validation errors](https://docs.pydantic.dev/latest/concepts/validators/#raising-validation-errors), accessed 2026-12-27
- [Validators § Using the annotated pattern](https://docs.pydantic.dev/latest/concepts/validators/#using-the-annotated-pattern), accessed 2026-12-27
- [Validators § Validation data](https://docs.pydantic.dev/latest/concepts/validators/#validation-data), accessed 2026-12-27
