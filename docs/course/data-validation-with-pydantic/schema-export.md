# Schema export

## The concept

A Pydantic model can describe itself as JSON Schema, compliant with JSON Schema Draft 2020-12 and OpenAPI 3.1 ([JSON Schema § Generating JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/#generating-json-schema)). `BaseModel.model_json_schema()` returns it for a model, `TypeAdapter.json_schema()` for any type. Types, `Literal`s, constraints such as `min_length` and `pattern`, and `extra='forbid'` (as `additionalProperties: false`) all appear in the schema.

What does not appear: logic in validators. A schema can say `chosen` is a non-empty string; it cannot say `chosen` names an option. The schema tells a writer the shape; validation still has to run.

The point of exporting is one source of truth. Another program, a form generator, or a language model reads the schema; the same model validates what comes back. Change the model and both sides change.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Export | `validate --schema` (`de2a08d:learning_curve/validate.py:L44-46`) | Print `Decision.model_json_schema()`. |
| Consumers | `de2a08d:skills/learning-curve/SKILL.md:L53`, `de2a08d:skills/decision/SKILL.md:L27` | Both decision-writing skills print the schema before writing. |

### Traced flow: `/decision` collects fields

1. The skill runs `validate --schema`. The flag returns before reading stdin (`de2a08d:learning_curve/validate.py:L44-46`), so it does not hang waiting for a payload.
2. The model reads the schema: required fields, the `status` union, `options_considered` with `minItems: 2`.
3. It asks the user only for what is missing, writes the payload, and runs `validate`.
4. `validate` checks what the schema could not say: `chosen` names an option, a provisional decision has an upgrade trigger.

Decision: **schema is a flag on `validate`, not a subcommand** ([ADR 0007](../../decisions/0007-schema-is-a-flag-on-validate-not-a-subcommand.md)). Subcommands (`validate check`, `validate schema`) would make invalid combinations impossible to type; the flag is a three-line branch in the same entry point. The ADR is provisional and names its cost: `--schema payload.json` silently ignores the file.

## Footnotes

- The concept-note skill has no schema export; its field rules are written out in the skill body instead (`de2a08d:skills/learning-curve/SKILL.md:L55`).

## Sources

- [JSON Schema § Generating JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/#generating-json-schema), accessed 2026-12-18
