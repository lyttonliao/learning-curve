# Data validation with Pydantic

A skill stages JSON that a language model wrote: a decision, or a batch of concept notes. Before anything reaches disk, one call has to reject every wrong part of it, with errors precise enough for the model to fix on the next attempt.

## The model

Validating input against a Pydantic model is one pass in three steps. First, each field: its value is checked against the field's type, which may convert it (`"2"` to `2`), then against its constraints, such as a minimum length; keys that match no field are handled by the model's `extra` setting. Every failure, in every field and every list item, is collected. Second, only if every field passed, the model's own validators run, for rules across fields. Third, the result: an instance whose fields have their declared types, or one `ValidationError` holding a list of errors, each with a `type`, a `loc` (the path to the failing value) and a `msg` ([Error Handling](https://docs.pydantic.dev/latest/errors/errors/#_top)). Two things come from outside the pass: a context object the caller hands to validators, and a JSON Schema export of the declared part of the model.

| Part of the model | Question | Section |
|---|---|---|
| Step 1: types, constraints, extra keys | What does one field accept? | Models and types |
| Step 1: conversion | When does `"2"` count as an integer? | Strict vs lax |
| Step 2 and the error list | Where does a rule across fields go, and what does its error look like? | Field vs model validators |
| State from the caller | How does a validator check a file it cannot see? | Validation context |
| The declared part, exported | How does the writer learn the shape before writing? | Schema export |

Every rule about a payload's own shape and content lives on the models in `learning_curve/models.py`; the CLIs add only checks that need run state, such as a missing `--session` (`6c3f50b:learning_curve/notes.py:L40-44`). Changing a field, or adding a citation kind, means knowing which step of the pass a rule runs in and what error the model gets back.

## Sections

1. [Models and types](models-and-types.md) (used): step 1, types, constraints and extra keys.
2. [Strict vs lax](strict-vs-lax.md) (used): step 1, conversion.
3. [Field vs model validators](field-vs-model-validators.md) (used): step 2 and the error list.
4. [Validation context](validation-context.md) (used): state from the caller.
5. [Schema export](schema-export.md) (used): the declared part, exported.

The repo pins Pydantic 2.14.3 in its lock file. The cited docs are Pydantic's latest; every feature used here is in 2.x.

## Sources

- [Error Handling](https://docs.pydantic.dev/latest/errors/errors/#_top), accessed 2026-12-25
