# Structured output

## The concept

A program that asks a language model for data gets text back. Prose has no fields to read, and text that looks like JSON can still miss a field, add one, or hold `"2"` or `"two"` where the code needs the number `2` ([Strict tool use § Why strict tool use matters for agents](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use#why-strict-tool-use-matters-for-agents)).

### What structured output is

Structured output means the program states the shape of the answer as a JSON Schema, and the model answers with JSON in that shape, which code parses into typed values ([Structured outputs § How structured outputs work](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#how-it-works)). It has five stages:

1. **Define.** Write the schema by hand, or export it from a type in your code, such as a Pydantic model's `model_json_schema()` (see [Schema export](../data-validation-with-pydantic/schema-export.md)). One definition then serves both the request and the check.
2. **Send.** There are two paths. *Enforced*: the Claude API takes the schema in `output_config.format` with `type: "json_schema"` and returns JSON that follows it; `strict: true` on a tool definition does the same for that tool's inputs ([Structured outputs § Basic usage](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#usage), [§ When to use structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#why-use-structured-outputs)). *Requested*: the schema or an example goes in the prompt ([Increase output consistency § Specify the output format you want](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency#specify-the-desired-output-format)), and nothing holds the model to it.
3. **Generate.** The model writes the JSON. In enforced JSON output, required properties come in the schema's order ([Schema rules § Property ordering](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules#property-ordering)).
4. **Check.** Read the stop reason, then parse and validate the JSON against the same schema. Even enforced output can fail to match "in rare cases" ([§ How structured outputs work](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#how-it-works)); requested output fails more often. The check runs on both paths.
5. **Use.** Code reads typed fields by name and never parses the text again.

The docs' own example extracts a sales lead from an email. Written as a Pydantic model, its schema export is the docs' schema, and a reply validates into an instance (the reply here is illustrative; no API was called):

```
class Contact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    email: str
    plan_interest: str
    demo_requested: bool

Contact.model_json_schema()      # abridged
reply = '{"name": "John Smith", "email": "john@example.com", "plan_interest": "Enterprise", "demo_requested": true}'
Contact.model_validate_json(reply)
```

```
{"additionalProperties": false, "properties": {"name": {"title": "Name", "type": "string"}, ...}, "required": ["name", "email", "plan_interest", "demo_requested"], ...}
Contact(name='John Smith', email='john@example.com', plan_interest='Enterprise', demo_requested=True)
```

A reply that renames one key fails, with one error per fault:

```
bad = '{"name": "John Smith", "email": "john@example.com", "plan": "Enterprise", "demo_requested": true}'
Contact.model_validate_json(bad)
```

```
{'type': 'missing', 'loc': ('plan_interest',), 'msg': 'Field required'}
{'type': 'extra_forbidden', 'loc': ('plan',), 'msg': 'Extra inputs are not permitted'}
```

**What `json.loads` does not do.** `json.loads(bad)` returns `{'name': 'John Smith', 'email': 'john@example.com', 'plan': 'Enterprise', 'demo_requested': True}` without complaint. Parsing proves the text is JSON; it says nothing about which keys are there or what their values are. Only a schema check turns "looks right" into "has the fields the code reads".

### Rules

**Make every property required, and allow null for a value that may be absent.** For a required property that cannot be null, Claude "might make up a value"; an optional property it "might also skip", even when the input has the value ([Troubleshooting structured outputs § A value is made up or missing](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting#a-value-is-made-up-or-missing)). `phone: str | None` with no default exports as `"required": ["phone"]` with `"anyOf": [{"type": "string"}, {"type": "null"}]`: the model must write the key, and may write `null`. Left out, it fails as `missing`.

**Field order is part of the prompt, so put the reason before the verdict.** The model writes one token after another, so a field written first can shape the fields after it, and never the reverse. `class Verdict(BaseModel): reason: str; grade: int` exports its properties as `['reason', 'grade']`; the model writes its reason before it commits to a grade.

**Enforcement covers the shape, not every constraint, so validate anyway.** The API "doesn't enforce string lengths or some nonstandard keywords" ([Structured outputs § Considerations](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#important-considerations)). `Field(max_length=280)` exports as `"maxLength": 280`, and only your validator rejects a 300-character value: `{'type': 'string_too_long', 'loc': ('text',), 'msg': 'String should have at most 280 characters'}`.

**Check the stop reason before you parse.** A refusal comes back as `stop_reason: "refusal"` and may not match the schema; a reply cut off at the token limit has `stop_reason: "max_tokens"` and may be incomplete ([Troubleshooting § Claude refuses the request](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting#claude-refuses-the-request), [§ The JSON is cut off](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting#the-json-is-cut-off)). Validated anyway, cut-off JSON fails as a whole: `{'type': 'json_invalid', 'loc': (), 'msg': 'Invalid JSON: EOF while parsing a string at line 1 column 26'}`.

## In this repo

The skills run inside Claude Code, not through the API, so there is no `output_config.format`: this repo takes the requested path, and validation is the only thing that holds the model to the shape. Every model the model writes to extends one base, `Strict`, whose `extra="forbid"` is the docs' `"additionalProperties": false` (`6c3f50b:learning_curve/models.py:L10-13`).

### Map

| Piece | Code | Job |
|---|---|---|
| Base | `Strict` (`6c3f50b:learning_curve/models.py:L10-13`) | Unknown keys are errors; strings are trimmed. |
| Records | `Decision` (`6c3f50b:learning_curve/models.py:L109-120`), `Concept` (`6c3f50b:learning_curve/models.py:L170-184`) | The two shapes a skill stages. |
| Evidence | `Source` (`6c3f50b:learning_curve/models.py:L42-53`) | A `kind` plus a `ref` whose format depends on the kind. |
| Ordered answers | `Grade`, `Rubric` (`6c3f50b:learning_curve/models.py:L145-158`) | A reason before each grade; one named field per graded question. |
| Schema out | `validate --schema` (`6c3f50b:learning_curve/validate.py:L45-47`) | Prints the `Decision` JSON Schema from the model. |

### Traced flow: `/learning-curve` stages a decision

1. **Define.** `Decision` lists its fields on top of `Strict` (`6c3f50b:learning_curve/models.py:L109-120`). Its evidence is a nested `Source`, not one encoded string. Decision: **a nested model, not one string** ([ADR 0002](../../decisions/0002-source-is-a-nested-model-not-one-encoded-string.md)). A string such as `code:<sha>:...` would need hand-parsing, and URLs contain colons; nested, `kind` is checked as a `Literal` and an error names the field that failed.

2. **Send (requested).** The skill tells the model to print the schema with `validate --schema` (`6c3f50b:skills/learning-curve/SKILL.md:L53`), which prints `Decision.model_json_schema()` before reading any input (`6c3f50b:learning_curve/validate.py:L45-47`). The prompt and the validator read one definition, so they cannot drift. ([ADR 0007](../../decisions/0007-schema-is-a-flag-on-validate-not-a-subcommand.md) gives a narrower reason for making it a flag: the guide's spec asks for one.)

3. **Generate.** The model writes `.course/staged/<session_id>-decision-<k>.json` (`6c3f50b:skills/learning-curve/SKILL.md:L101`). For a concept note, field order does prompt work: `Grade` puts `reason` before `grade` "so the model reasons before it grades" (`6c3f50b:learning_curve/models.py:L145-149`), and `Rubric` names each graded question instead of taking a list (`6c3f50b:learning_curve/models.py:L152-158`), so an answer cannot land in the wrong slot and still validate.

4. **Check.** The skill runs `validate --session <session_id> <file>` (`6c3f50b:skills/learning-curve/SKILL.md:L101`), which validates the file against the same `Decision` (`6c3f50b:learning_curve/validate.py:L25`). What happens to a failure is the next section, [Validate, then retry](validate-then-retry.md).

5. **Use.** A valid decision is printed back normalized, `decision.model_dump_json(indent=2)` (`6c3f50b:learning_curve/validate.py:L54`), with trimmed strings and typed values, ready for `adr` to write.

Notes: [`extra="forbid"` turns a hallucinated key into an error](../../concepts/extra-forbid-turns-a-hallucinated-key-into-an-error.md), [Name each LLM answer; a list carries meaning only by position](../../concepts/name-each-llm-answer-a-list-carries-meaning-only-by-position.md), [Reject a model's slip instead of patching it in code](../../concepts/reject-a-model-s-slip-instead-of-patching-it-in-code.md)

## Footnotes

- `grade` is `strict=True` (`6c3f50b:learning_curve/models.py:L149`): lax mode would turn `true` and `"2"` into `1` and `2`. See [Strict vs lax](../data-validation-with-pydantic/strict-vs-lax.md).
- On the API, a property that asks for step-by-step reasoning can trigger a `reasoning_extraction` refusal; the docs advise asking for a short explanation ([Troubleshooting § Claude refuses the request](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting#claude-refuses-the-request)). The skill asks for a one-line `reason` (`6c3f50b:skills/learning-curve/SKILL.md:L70`).

## Sources

- [Strict tool use § Why strict tool use matters for agents](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use#why-strict-tool-use-matters-for-agents), accessed 2026-12-27
- [Structured outputs § How structured outputs work](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#how-it-works), accessed 2026-12-27
- [Structured outputs § Basic usage](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#usage), accessed 2026-12-27
- [Structured outputs § When to use structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#why-use-structured-outputs), accessed 2026-12-27
- [Structured outputs § Considerations](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#important-considerations), accessed 2026-12-27
- [Schema rules § Property ordering](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules#property-ordering), accessed 2026-12-27
- [Troubleshooting structured outputs § A value is made up or missing](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting#a-value-is-made-up-or-missing), accessed 2026-12-27
- [Troubleshooting structured outputs § Claude refuses the request](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting#claude-refuses-the-request), accessed 2026-12-27
- [Troubleshooting structured outputs § The JSON is cut off](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting#the-json-is-cut-off), accessed 2026-12-27
- [Increase output consistency § Specify the output format you want](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency#specify-the-desired-output-format), accessed 2026-12-27
