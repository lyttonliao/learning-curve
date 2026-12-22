# Data validation with Pydantic

Chapter 2 said code checks the model's output before anything is written. Pydantic is that code. Every payload a skill stages, a decision or a list of concept notes, is parsed into a Pydantic model, and every rule about the payload's own shape and content lives on the model: required fields, formats, cross-field rules, citations that must exist. The CLIs add only the checks that need run state, such as a missing `--session` or two notes for the same target (`de2a08d:learning_curve/notes.py:L39-60`).

## What the topic is made of

Pydantic validates data against Python type hints. A class declares fields with types; validating input either returns an instance whose fields have those types or raises one `ValidationError` listing every failure ([Models § Error handling](https://docs.pydantic.dev/latest/concepts/models/#error-handling)). Around that core:

- **Types and constraints** decide what a single field accepts.
- **Validators** add rules the types cannot state: per field, or across fields on the whole model.
- **Validation context** lets a rule read outside state, such as which lines exist in a file.
- **Strict vs lax mode** decides whether `"2"` is accepted as the integer 2.
- **Schema export** turns the model into JSON Schema, the format another program, or a model, can read.

The repo pins Pydantic 2.14.3 (`de2a08d:pyproject.toml:L5-7` sets the floor; the lock file pins it). The cited docs are Pydantic's latest; every feature used here is in 2.x.

## Sections

1. [Models and types](models-and-types.md) (used): fields, constraints and what happens to extra keys.
2. [Field vs model validators](field-vs-model-validators.md) (used): one value or the whole model.
3. [Validation context](validation-context.md) (used): rules that need outside state.
4. [Strict vs lax](strict-vs-lax.md) (used): coercion, and where to turn it off.
5. [Schema export](schema-export.md) (used): one model, read by both the prompt and the validator.

## Sources

- [Models § Error handling](https://docs.pydantic.dev/latest/concepts/models/#error-handling), accessed 2026-12-18
