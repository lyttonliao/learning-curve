# Structured output

## The concept

Structured output means the model returns data in a shape a program can parse, defined by a schema, instead of free text. Without enforcement, a model asked for JSON can still produce parsing errors, missing required fields, inconsistent types and schema violations ([Structured outputs § Why use structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#why-use-structured-outputs)).

There are two ways to get it:

1. **Enforced by the API.** The Claude API takes a JSON Schema in `output_config.format`, and Claude returns JSON matching it ([§ How it works](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#how-it-works)). Even then the docs list cases that can break the schema: a refusal, a response cut off at `max_tokens`, and enum values that differ only in capitalization ([§ Invalid outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#invalid-outputs)).
2. **Requested in the prompt.** Give the model the format precisely ([Increase output consistency § Specify the output format you want](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency#specify-the-desired-output-format)), then validate what comes back. Nothing guarantees the shape, so validation is mandatory, not a safety net.

Either way the schema is a contract, and it is most useful when the program owns it: one definition that both the prompt and the validator read.

Example: the docs' request asks for `name`, `email`, `plan_interest` and `demo_requested` with `"additionalProperties": false`. A reply with a fifth key, or with `demo_requested: "yes"`, breaks the contract.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Base model | `Strict` (`de2a08d:learning_curve/models.py:L10-13`) | Unknown keys are errors; strings are trimmed. |
| Record models | `Decision` (`de2a08d:learning_curve/models.py:L109-120`), `Concept` (`de2a08d:learning_curve/models.py:L170-185`) | The two shapes the model writes. |
| Evidence model | `Source` (`de2a08d:learning_curve/models.py:L42-53`) | `kind` plus a `ref` whose format depends on the kind. |
| Schema export | `validate --schema` (`de2a08d:learning_curve/validate.py:L44-46`) | Prints the Decision JSON Schema from the model. |

The skills run inside Claude Code, so there is no `output_config.format`: this is path 2. The model writes a JSON file to `.course/staged/`, and Python validates it.

### Traced flow: from Pydantic model to the JSON the model writes

1. The program owns the shape. Every record model extends `Strict` (`de2a08d:learning_curve/models.py:L10-13`):

   ```
   class Strict(BaseModel):
       """Base model: unknown keys are errors and strings are trimmed."""

       model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
   ```

   `extra="forbid"` is the same rule as the docs' `"additionalProperties": false`: a misspelled key is an error, not a silently dropped field.

2. The skill prints the schema from that model (`de2a08d:learning_curve/validate.py:L44-46`):

   ```
   if args.schema:  # before any stdin read, which would hang without a pipe
       print(json.dumps(Decision.model_json_schema(), indent=2))
       return 0
   ```

   The `learning-curve` skill tells the model to run it before writing a decision (`de2a08d:skills/learning-curve/SKILL.md:L53`). The prompt and the validator read one definition, `Decision.model_json_schema()`, so the two cannot drift. ([ADR 0007](../../decisions/0007-schema-is-a-flag-on-validate-not-a-subcommand.md)'s own reason for the flag is narrower: the guide's spec asks for it.)

3. Field order is part of the prompt. `Grade` puts `reason` before `grade` (`de2a08d:learning_curve/models.py:L145-149`):

   ```
   class Grade(Strict):
       """One graded dimension: the reason comes first so the model reasons before it grades."""

       reason: NonEmpty
       grade: Annotated[int, Field(ge=0, le=3, strict=True)]  # strict: true and "2" are not grades
   ```

   The model writes tokens in order, so the reason is written before the number it justifies.

4. The model writes, for example, `{"kind": "code", "ref": "de2a08d:learning_curve/models.py:L10-13"}` as a source. Decision: **a nested model, not one string** ([ADR 0002](../../decisions/0002-source-is-a-nested-model-not-one-encoded-string.md)). One string such as `code:de2a08d:...` would need hand-parsing, and URLs contain colons. Nested, Pydantic checks `kind` as a `Literal`, and an error names the field that failed.

## Footnotes

- `strict=True` on `grade` rejects `true` and `"2"`, which lax mode would coerce to `1` and `2` (`de2a08d:learning_curve/models.py:L149`). Strict vs lax is covered in the Pydantic chapter.

## Sources

- [Structured outputs § Why use structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#why-use-structured-outputs), accessed 2026-12-18
- [Structured outputs § How it works](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#how-it-works), accessed 2026-12-18
- [Structured outputs § Invalid outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#invalid-outputs), accessed 2026-12-18
- [Increase output consistency § Specify the output format you want](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency#specify-the-desired-output-format), accessed 2026-12-18
