# Field vs model validators

## The concept

Types and constraints cover what one value may be. A validator is a function for the rules they cannot state. Pydantic has two scopes ([Validators § Field validators](https://docs.pydantic.dev/latest/concepts/validators/#field-validators), [§ Model validators](https://docs.pydantic.dev/latest/concepts/validators/#model-validators)):

| | Field validator | Model validator |
|---|---|---|
| Sees | One field's value | The whole model |
| Use for | A rule about one value: "must be even" | A rule across fields: "password and password_repeat match" |
| Declared with | `AfterValidator` in `Annotated`, or `@field_validator` | `@model_validator(mode=...)` |

Each comes in modes. An **after** validator runs after Pydantic's own validation, so it gets typed values; the docs call after validators "generally more type safe". A **before** validator gets the raw input, which "could be any arbitrary object". A validator raises `ValueError` to reject; Pydantic turns that into a `value_error` in the `ValidationError`. An after model validator should return the validated instance.

Order matters: field validation runs first, and an after model validator runs only once the fields are valid. A payload with a bad field and a broken cross-field rule reports the field error first; the cross-field rule surfaces on the next attempt.

Example: `chosen` must name one of `options_considered`. No type for `chosen` alone can say that; it needs both fields, so it is a model validator.

## In this repo

### Map

The repo writes only **after model validators**; single-field rules are all types and constraints.

| Validator | Code | Rule |
|---|---|---|
| `Source.check_ref_matches_kind` | `de2a08d:learning_curve/models.py:L55-64` | `ref` fits the pattern for `kind`; a line range is not reversed. |
| `Source.check_ref_is_entry_marker` | `de2a08d:learning_curve/models.py:L66-82` | A transcript ref starts an entry (needs validation context). |
| `Source.check_code_ref_exists` | `de2a08d:learning_curve/models.py:L83-99` | A code ref's file and line exist (needs validation context). |
| `Source.check_accessed_only_for_doc` | `de2a08d:learning_curve/models.py:L101-106` | `accessed` is set for a doc source, and only for one. |
| `Decision.check_valid_chosen` | `de2a08d:learning_curve/models.py:L122-127` | `chosen` names an option. |
| `Decision.check_upgrade_trigger` | `de2a08d:learning_curve/models.py:L129-134` | A provisional decision has an upgrade trigger. |
| `Decision.check_unique_option_names` | `de2a08d:learning_curve/models.py:L136-142` | Option names are unique. |
| `Concept.check_refs_cite_own_sessions` | `de2a08d:learning_curve/models.py:L197-207` | Transcript refs name a session in `session_ids`. |

Most read two fields, such as `ref` against `kind` or `chosen` against `options_considered`. The unique-option-names rule reads one field and is still a model validator ([ADR 0009](../../decisions/0009-reject-duplicate-option-names.md)).

### Traced flow: a decision whose `chosen` is not an option

1. Field validation passes: every field has the right type.
2. The after model validators run in definition order. `check_valid_chosen` (`de2a08d:learning_curve/models.py:L122-127`):

   ```
   @model_validator(mode="after")
   def check_valid_chosen(self) -> Self:
       """Require `chosen` to name one of the options exactly."""
       if not any(option.name == self.chosen for option in self.options_considered):
           raise ValueError(f"chosen {self.chosen!r} is not a valid option")
       return self
   ```

3. The `ValueError` becomes `{"type": "value_error", "loc": [], "msg": "Value error, chosen 'SQLite' is not a valid option"}`. `loc` is empty: the error belongs to the model, not one field.
4. The validators after it do not run. Decision: **one validator per rule** ([ADR 0003](../../decisions/0003-one-model-validator-per-cross-field-rule.md)). One collecting validator would report every violation in one pass; separate methods are each easy to find and test. The cost: a payload breaking two rules shows one error per attempt, which the retry loop absorbs.

5. `check_unique_option_names` exists because of `check_valid_chosen`: with two options of the same name, "`chosen` names one" becomes ambiguous ([ADR 0009](../../decisions/0009-reject-duplicate-option-names.md)).

## Footnotes

- `check_refs_cite_own_sessions` catches a ref from the wrong session, not a line that does not exist; that check needs outside state (see [Validation context](validation-context.md)).

## Sources

- [Validators § Field validators](https://docs.pydantic.dev/latest/concepts/validators/#field-validators), accessed 2026-12-18
- [Validators § Model validators](https://docs.pydantic.dev/latest/concepts/validators/#model-validators), accessed 2026-12-18
