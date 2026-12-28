# Data validation with Pydantic

Any program that reads data it did not write, such as a request body, a config file or a language model's JSON, has to decide at the door whether that data has the shape the code assumes. Checks scattered through the code catch a bad value late, far from where it entered, and report one fault at a time.

## The model

A Pydantic model is a class that describes one shape of data, and its life has four stages ([Models § Basic model usage](https://docs.pydantic.dev/latest/concepts/models/#basic-model-usage)):

1. **Define.** You write the shape as annotated fields; when the class is created, Pydantic builds a validator from them.
2. **Validate (in).** Outside data goes through that validator in one pass. Each field's value is converted to the field's type if it can be, then checked against its constraints; keys that match no field are handled by the model's `extra` setting. Validators you write run inside the same pass: model-level ones only once every field has passed. The caller may hand the pass a context object for state the data does not carry. The pass collects every fault and ends in one of two results: an instance, or one `ValidationError` listing each fault with a `type`, a `loc` (the path to the failing value) and a `msg` ([Error Handling](https://docs.pydantic.dev/latest/errors/errors/#_top)).
3. **Use.** Code that holds an instance relies on its declared types without checking again.
4. **Dump (out).** The instance turns back into plain data or JSON; the class itself can also be exported as a JSON Schema, so whoever writes the data knows the shape before writing.

Every section below builds on one of these stages.

## In this repo

Skills stage JSON that a language model wrote, a decision or a batch of concept notes, and the CLIs validate it before anything reaches disk, returning the error list as JSON so the model can fix every fault on its next attempt. Every rule about a payload's own shape and content lives on the models in `learning_curve/models.py`; the CLIs add only checks that need run state, such as a missing `--session` (`6c3f50b:learning_curve/notes.py:L40-44`).

## Sections

1. [Models and types](models-and-types.md) (used): the whole lifecycle, and define: fields, types, constraints, extra keys.
2. [Strict vs lax](strict-vs-lax.md) (used): validate, the conversion step.
3. [Field vs model validators](field-vs-model-validators.md) (used): validate, the rules you write in code, and the order they run in.
4. [Validation context](validation-context.md) (used): validate, with state from the caller.
5. [Schema export](schema-export.md) (used): define, exported for whoever writes the data.

The repo pins Pydantic 2.14.3 in its lock file. The cited docs are Pydantic's latest; every feature used here is in 2.x.

## Sources

- [Models § Basic model usage](https://docs.pydantic.dev/latest/concepts/models/#basic-model-usage), accessed 2026-12-27
- [Error Handling](https://docs.pydantic.dev/latest/errors/errors/#_top), accessed 2026-12-25
