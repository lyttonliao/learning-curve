# Schema export

## The concept

Whoever writes the data a program validates, another team's service, a frontend form, a language model, needs to know its shape before writing it. A description written by hand, in a README or a prompt, drifts from the validator the first time a field changes, and the writer learns the new shape only from a rejection.

### What a schema export is

JSON Schema is a standard JSON vocabulary for describing JSON data: each property's type, which keys are required, ranges and lengths. A schema export is a JSON Schema document generated from a model's declared fields, so it describes what the model's validator checks, and it is regenerated whenever the model changes ([JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/#_top)). It sits between the [define and validate stages](models-and-types.md):

1. **Define.** The model's fields, their types, `Literal`s and constraints, its `extra` setting, its docstring and any `Field(description=...)` are what the export reads.
2. **Export.** `Model.model_json_schema()` returns the schema as a dict, compliant with JSON Schema Draft 2020-12 and OpenAPI 3.1; `TypeAdapter(T).json_schema()` does the same for a type that is not a model, such as `list[Model]` ([JSON Schema § Generating JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/#generating-json-schema)).
3. **Publish.** `json.dumps` turns the dict into text for a committed file, an API document or a prompt. Any tool that reads JSON Schema can read the same text.
4. **Write and return.** The writer sends data that follows the schema, and the data still goes through validation.

A model with a docstring, a nested model, constraints, a description, an optional field and a model validator:

```
class Option(BaseModel):
    name: str

class Dec(BaseModel):
    """A recorded decision."""
    model_config = ConfigDict(extra="forbid")
    status: Literal["provisional", "accepted"]
    options: Annotated[list[Option], Field(min_length=2)]
    chosen: Annotated[str, Field(min_length=1, description="Name of one option.")]
    note: str | None = None

    @model_validator(mode="after")
    def check(self) -> Self: ...  # chosen must name an option
```

`Dec.model_json_schema()`, keys as Pydantic orders them:

```
{"$defs": {"Option": {"properties": {"name": {"title": "Name", "type": "string"}}, "required": ["name"], "title": "Option", "type": "object"}},
 "additionalProperties": false,
 "description": "A recorded decision.",
 "properties": {"status": {"enum": ["provisional", "accepted"], "title": "Status", "type": "string"},
                "options": {"items": {"$ref": "#/$defs/Option"}, "minItems": 2, "title": "Options", "type": "array"},
                "chosen": {"description": "Name of one option.", "minLength": 1, "title": "Chosen", "type": "string"},
                "note": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "title": "Note"}},
 "required": ["status", "options", "chosen"], "title": "Dec", "type": "object"}
```

Each declared fact has a place: the `Literal` is an `enum`, `min_length` is `minItems` or `minLength`, `extra="forbid"` is `additionalProperties: false`, the nested model is a `$ref` into `$defs`, and only fields without a default are `required`. The rule that `chosen` names an option is nowhere. A payload that follows the schema exactly, with `"chosen": "zzz"`, still fails validation:

```
Value error, chosen 'zzz' is not an option
```

**What `model_dump_json()` does not do.** A dump serializes one instance, `{"status":"accepted","options":[{"name":"pg"},{"name":"sqlite"}],"chosen":"pg","note":null}`, so it shows one valid payload. It does not say which keys are required, which values `status` allows, or that two options is the minimum; the schema describes every valid payload, and the docs warn not to confuse the two.

### Rules

**The schema gives the declared shape, so validation still runs.** Validator code, a field's or a model's, is not declared, so it does not appear. Treat the schema as the writer's guide and the validator as the check; never accept data because a schema validator in another language passed it.

**Docstrings and descriptions are part of the schema.** A model's docstring becomes its `description`, and `Field(description=...)`, `title` and `examples` go on the field ([JSON Schema § Field-level customization](https://docs.pydantic.dev/latest/concepts/json_schema/#field-level-customization)). Editing either changes what every writer reads; when the writer is a language model, they are prompt text.

**The default export describes input.** `model_json_schema()` uses `mode='validation'`, the shape validation accepts; `mode='serialization'` describes what a dump produces, and the two can differ ([JSON Schema § Configuring the JsonSchemaMode](https://docs.pydantic.dev/latest/concepts/json_schema/#configuring-the-jsonschemamode)). For `a: Decimal = Decimal("12.34")`:

```
validation:     {'anyOf': [{'type': 'number'}, {'type': 'string'}], 'default': '12.34', 'title': 'A'}
serialization:  {'default': '12.34', 'title': 'A', 'type': 'string'}
```

Publish the validation schema to writers of input, the serialization schema to readers of output.

**A committed copy needs a test that it matches.** Generate the file from the model, never edit it by hand, and compare the two after `json.loads`, so formatting and key order do not matter. Add a field and forget to regenerate, and the test fails.

## In this repo

The skills that write a decision print its schema before collecting fields, so the language model writing the payload reads the shape from the validator itself. The convention: the schema is only ever generated from `Decision`, and a test keeps the committed copy in step.

### Map

| Piece | Code | Job |
|---|---|---|
| Export | `validate --schema` (`6c3f50b:learning_curve/validate.py:L45-47`) | Print `Decision.model_json_schema()`. |
| Committed copy | `schemas/decision.schema.json`, `test_committed_schema_matches_model` (`6c3f50b:tests/test_validate.py:L86-88`) | Fails when the model changes and the file is not regenerated. |
| Consumers | `6c3f50b:skills/decision/SKILL.md:L27`, `6c3f50b:skills/learning-curve/SKILL.md:L53` | Both decision-writing skills print the schema before writing. |

### Traced flow: `/decision` collects fields

1. **Define.** `Decision`'s fields, its `Status` union, `options_considered` with `min_length=2`, and its docstring, "An architecture decision record (ADR)." (`6c3f50b:learning_curve/models.py:L109-120`).
2. **Export.** The skill runs `validate --schema`, which prints `json.dumps(Decision.model_json_schema(), indent=2)` and returns before reading stdin (`6c3f50b:learning_curve/validate.py:L45-47`), so it does not wait for a payload that never comes.
3. **Publish.** The model reads the schema: required fields, the `status` union, `options_considered` with `minItems: 2`, and the docstring as the description. It asks the user only for what is missing, writes the payload, and runs `validate`.
4. **Write and return.** `validate` checks what the schema could not say: `chosen` names an option, a provisional decision has an upgrade trigger. The drift test compares the committed file with the model: `assert committed == Decision.model_json_schema()` (`6c3f50b:tests/test_validate.py:L88`).

Decision: **schema is a flag on `validate`, not a subcommand** ([ADR 0007](../../decisions/0007-schema-is-a-flag-on-validate-not-a-subcommand.md)). Subcommands (`validate check`, `validate schema`) would make invalid combinations impossible to type; the flag is a three-line branch in the same entry point. The ADR is provisional and names its cost: `--schema payload.json` silently ignores the file.

Notes: [Generate the schema from the model and test for drift](../../concepts/generate-the-schema-from-the-model-and-test-for-drift.md), [Pydantic copies model docstrings into the JSON Schema](../../concepts/pydantic-copies-model-docstrings-into-the-json-schema.md), [`model_dump(mode="json")` converts to JSON types](../../concepts/model-dump-mode-json-converts-to-json-types.md)

## Footnotes

- The concept-note skill has no schema export; its field rules are written out in the skill body instead (`6c3f50b:skills/learning-curve/SKILL.md:L57`).
- A before, plain or wrap field validator can accept input the annotation does not describe; `json_schema_input_type=` on the validator puts that input type in the schema ([Validators § JSON Schema and field validators](https://docs.pydantic.dev/latest/concepts/validators/#json-schema-and-field-validators)). The repo has none.

## Sources

- [JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/#_top), accessed 2026-12-27
- [JSON Schema § Generating JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/#generating-json-schema), accessed 2026-12-27
- [JSON Schema § Field-level customization](https://docs.pydantic.dev/latest/concepts/json_schema/#field-level-customization), accessed 2026-12-27
- [JSON Schema § Configuring the JsonSchemaMode](https://docs.pydantic.dev/latest/concepts/json_schema/#configuring-the-jsonschemamode), accessed 2026-12-27
- [Validators § JSON Schema and field validators](https://docs.pydantic.dev/latest/concepts/validators/#json-schema-and-field-validators), accessed 2026-12-27
