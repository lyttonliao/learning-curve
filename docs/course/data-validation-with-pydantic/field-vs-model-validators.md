# Field vs model validators

## The concept

A decision's `chosen` must name one of its `options_considered`. No type for `chosen` alone can say that, so the rule needs code, and the code needs both fields.

A validator is a function Pydantic calls during the pass. A field validator sees one field's value; a model validator sees the whole model ([Validators § Field validators](https://docs.pydantic.dev/latest/concepts/validators/#field-validators), [§ Model validators](https://docs.pydantic.dev/latest/concepts/validators/#model-validators)). An *after* model validator runs on the built instance, so it runs only once every field has passed. A payload with a bad `count` and a `chosen` that names no option:

```
{'type': 'int_parsing', 'loc': ('count',), 'msg': 'Input should be a valid integer, unable to parse string as an integer', 'input': 'two'}
```

One error, though the payload breaks two rules. Fix `count`, and the next attempt reports the other:

```
{'type': 'value_error', 'loc': (), 'msg': "Value error, chosen 'SQLite' is not an option", 'input': {...}}
```

The first attempt never reached the model validator: with a field invalid, there was no instance to run it on.

**A rule across fields goes in an after model validator.** It gets typed values, not raw input: the docs call after validators "generally more type safe", where a *before* validator receives input that "could be any arbitrary object". It returns the instance, or raises:

```
@model_validator(mode="after")
def check_chosen(self) -> Self:
    if not any(o.name == self.chosen for o in self.options):
        raise ValueError(f"chosen {self.chosen!r} is not an option")
    return self
```

**A model validator's error has an empty `loc`.** It belongs to the model, not a field, as the second run shows: `'loc': ()`. A test or a retry prompt that looks for the field name finds nothing; match on `msg`, and put the field names in the message.

**Only `ValueError` and `AssertionError` become validation errors.** Pydantic catches those two (and its own `PydanticCustomError`) and adds them to the error list ([Validators § Raising validation errors](https://docs.pydantic.dev/latest/concepts/validators/#raising-validation-errors)). Anything else escapes the pass as itself. A validator that calls a helper, which fails to find `git`:

```
RAISED FileNotFoundError git not found
```

No `ValidationError`, so no JSON error list for the caller: the CLI crashes with a traceback. Catch the helper's exception and raise `ValueError`. Prefer `raise ValueError` to `assert`, which `python -O` removes.

This repo's `check_valid_chosen` is that validator, with the message naming the field: `raise ValueError(f"chosen {self.chosen!r} is not a valid option")` (`6c3f50b:learning_curve/models.py:L126`).

## In this repo

### Map

The repo writes only **after model validators**; single-field rules are all types and constraints.

| Validator | Code | Rule |
|---|---|---|
| `Source.check_ref_matches_kind` | `6c3f50b:learning_curve/models.py:L55-64` | `ref` fits the pattern for `kind`; a line range is not reversed. |
| `Source.check_ref_is_entry_marker` | `6c3f50b:learning_curve/models.py:L66-81` | A transcript ref starts an entry (needs validation context). |
| `Source.check_code_ref_exists` | `6c3f50b:learning_curve/models.py:L83-99` | A code ref's file and line exist (needs validation context). |
| `Source.check_accessed_only_for_doc` | `6c3f50b:learning_curve/models.py:L101-106` | `accessed` is set for a doc source, and only for one. |
| `Decision.check_valid_chosen` | `6c3f50b:learning_curve/models.py:L122-127` | `chosen` names an option. |
| `Decision.check_upgrade_trigger` | `6c3f50b:learning_curve/models.py:L129-134` | A provisional decision has an upgrade trigger. |
| `Decision.check_unique_option_names` | `6c3f50b:learning_curve/models.py:L136-142` | Option names are unique. |
| `Concept.check_refs_cite_own_sessions` | `6c3f50b:learning_curve/models.py:L195-205` | Transcript refs name a session in `session_ids`. |
| `code_context.line_count` | `6c3f50b:learning_curve/code.py:L74-78` | Turns a missing git into a `ValueError`, so it reaches the error list. |

Most read two fields, such as `ref` against `kind`. The unique-option-names rule reads one field and is still a model validator ([ADR 0009](../../decisions/0009-reject-duplicate-option-names.md)).

### Traced flow: a decision whose `chosen` is not an option

1. Field validation passes: every field has the right type.
2. The after model validators run in definition order. `check_valid_chosen` (`6c3f50b:learning_curve/models.py:L122-127`) raises `ValueError`, which becomes `{"type": "value_error", "loc": [], "msg": "Value error, chosen 'SQLite' is not a valid option"}`.
3. The validators after it do not run. Decision: **one validator per rule** ([ADR 0003](../../decisions/0003-one-model-validator-per-cross-field-rule.md)). One collecting validator would report every violation in one pass; separate methods are each easy to find and test. The cost: a payload breaking two rules shows one error per attempt, which the retry loop absorbs.
4. The tests match these errors on `msg`, because `loc` is empty (`6c3f50b:tests/test_models.py:L100-105`).
5. `check_unique_option_names` exists because of `check_valid_chosen`: with two options of the same name, "`chosen` names one" becomes ambiguous ([ADR 0009](../../decisions/0009-reject-duplicate-option-names.md)).

## Footnotes

- `check_ref_is_entry_marker` splits `ref` on `":L"` without checking the format, because `check_ref_matches_kind`, defined above it, already rejected a malformed ref (`6c3f50b:learning_curve/models.py:L76`).
- `check_refs_cite_own_sessions` catches a ref from the wrong session, not a line that does not exist; that check needs outside state (see [Validation context](validation-context.md)).

## Sources

- [Validators § Field validators](https://docs.pydantic.dev/latest/concepts/validators/#field-validators), accessed 2026-12-25
- [Validators § Model validators](https://docs.pydantic.dev/latest/concepts/validators/#model-validators), accessed 2026-12-25
- [Validators § Raising validation errors](https://docs.pydantic.dev/latest/concepts/validators/#raising-validation-errors), accessed 2026-12-25
