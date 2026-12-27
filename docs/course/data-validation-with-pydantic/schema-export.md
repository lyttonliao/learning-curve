# Schema export

## The concept

The model writing a decision has to know its fields before it writes one, and a hand-written description of them drifts from the validator the first time a field changes.

`model_json_schema()` walks the same declared fields validation checks and writes them as JSON Schema, Draft 2020-12 ([JSON Schema § Generating JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/#generating-json-schema)); `TypeAdapter.json_schema()` does it for any type. Types, `Literal`s, constraints and `extra="forbid"` (as `additionalProperties: false`) all appear. A model's docstring becomes its `description`. Validator code is not declared, so it does not appear. A model with a docstring, two constrained fields and one model validator:

```
class Dec(BaseModel):
    """A recorded decision."""
    chosen: Annotated[str, Field(min_length=1)]
    options: Annotated[list[str], Field(min_length=2)]

    @model_validator(mode="after")
    def check(self) -> Self: ...  # chosen must be in options
```

```
{"description": "A recorded decision.",
 "properties": {"chosen": {"minLength": 1, "title": "Chosen", "type": "string"},
                "options": {"items": {"type": "string"}, "minItems": 2, "title": "Options", "type": "array"}},
 "required": ["chosen", "options"], "title": "Dec", "type": "object"}
```

The docstring is there. The rule that `chosen` is in `options` is not, anywhere.

**The schema gives the shape, so validation still runs.** A writer that follows the schema exactly can still send `chosen: "zzz"`. Only the model validator rejects it.

**A docstring is part of the schema, so it is prompt text.** Editing a model's docstring changes what the model writing a payload reads, and changes any committed copy of the schema.

**A committed copy needs a test that it matches.** Generate the file from the model, never by hand, and compare the two after `json.loads`, so formatting and key order do not matter: `assert committed == Decision.model_json_schema()` (`6c3f50b:tests/test_validate.py:L88`).

In this repo `validate --schema` prints the export before reading any input: `print(json.dumps(Decision.model_json_schema(), indent=2))` (`6c3f50b:learning_curve/validate.py:L46`).

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Export | `validate --schema` (`6c3f50b:learning_curve/validate.py:L45-47`) | Print `Decision.model_json_schema()`. |
| Committed copy | `schemas/decision.schema.json`, `test_committed_schema_matches_model` (`6c3f50b:tests/test_validate.py:L86-88`) | Fails when the model changes and the file is not regenerated. |
| Consumers | `6c3f50b:skills/decision/SKILL.md:L27`, `6c3f50b:skills/learning-curve/SKILL.md:L53` | Both decision-writing skills print the schema before writing. |

### Traced flow: `/decision` collects fields

1. The skill runs `validate --schema`. The flag returns before reading stdin (`6c3f50b:learning_curve/validate.py:L45-47`), so it does not wait for a payload that never comes.
2. The model reads the schema: required fields, the `status` union, `options_considered` with `minItems: 2`, and `Decision`'s docstring as the description.
3. It asks the user only for what is missing, writes the payload, and runs `validate`.
4. `validate` checks what the schema could not say: `chosen` names an option, a provisional decision has an upgrade trigger.

Decision: **schema is a flag on `validate`, not a subcommand** ([ADR 0007](../../decisions/0007-schema-is-a-flag-on-validate-not-a-subcommand.md)). Subcommands (`validate check`, `validate schema`) would make invalid combinations impossible to type; the flag is a three-line branch in the same entry point. The ADR is provisional and names its cost: `--schema payload.json` silently ignores the file.

## Footnotes

- The concept-note skill has no schema export; its field rules are written out in the skill body instead (`6c3f50b:skills/learning-curve/SKILL.md:L57`).

## Sources

- [JSON Schema § Generating JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/#generating-json-schema), accessed 2026-12-25
