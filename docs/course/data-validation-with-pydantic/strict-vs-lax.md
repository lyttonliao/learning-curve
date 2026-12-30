# Strict vs lax

## The concept

Outside data rarely arrives in the exact Python type a field declares: a query string carries `"42"`, an environment variable carries `"true"`, JSON has no date type. A validator that accepted only exact types would reject most real input; one that converted everything would hide input that is plainly wrong.

### What strict and lax mean

Lax and strict are the two ways a field's type check can treat input that is not already of the field's type ([Strict Mode](https://docs.pydantic.dev/latest/concepts/strict_mode/#_top)). Lax, the default, converts the input when the type defines a conversion for it; strict accepts only an instance of the type. A field's value meets the type check in three stages of the [validate stage](models-and-types.md):

1. **Input form.** The value arrives either as a Python object (`model_validate`) or as JSON text (`model_validate_json`). Some conversions depend on which.
2. **Type check.** Lax looks the input type up in the [Conversion Table](https://docs.pydantic.dev/latest/concepts/conversion_table/#_top) and converts it if the pair is listed; strict skips the conversion. Either way, an input that does not fit fails here.
3. **Constraints.** `ge`, `max_length`, `pattern` and the rest run on the value the type check produced, not on the raw input.

Lax converts only where no information is lost. Against a model `M` with `grade: Annotated[int, Field(ge=0, le=3)]`:

```
{"grade": "2"}    ->  M(grade=2)
{"grade": 2.0}    ->  M(grade=2)
{"grade": True}   ->  M(grade=1)
```

and it still refuses:

```
{"grade": 2.5}    ->  {'type': 'int_from_float', 'loc': ('grade',), 'msg': 'Input should be a valid integer, got a number with a fractional part', 'input': 2.5}
{"grade": "two"}  ->  {'type': 'int_parsing', 'loc': ('grade',), 'msg': 'Input should be a valid integer, unable to parse string as an integer', 'input': 'two'}
{"grade": 7}      ->  {'type': 'less_than_equal', 'loc': ('grade',), 'msg': 'Input should be less than or equal to 3', 'input': 7}
```

**What `int(x)` does not do.** Python's own conversion is looser and silent: `int(2.5)` returns `2`, dropping the fraction, where lax mode raises `int_from_float`. Lax mode is not "anything goes"; it is a fixed table of lossless conversions, and it reports every input outside the table.

### Rules

**Constraints see the converted value.** `True` became `1`, and `1` passed `ge=0`: the constraint never saw a boolean. A range check does not catch an input of the wrong kind once lax mode has converted it.

**Make a field strict where a converted value would hide a mistake.** `Field(strict=True)` makes one field strict even when the rest of the model is lax ([Strict Mode § At the field level](https://docs.pydantic.dev/latest/concepts/strict_mode/#at-the-field-level)). The same `True` against a strict `grade`:

```
{'type': 'int_type', 'loc': ('grade',), 'msg': 'Input should be a valid integer', 'input': True}
```

Choose per field by asking what the converted value would mean. A query string's `"42"` meant 42. A `true` where a number belongs means the writer misread the field.

**Strictness depends on the input form.** Strict mode still parses some strings when it validates JSON text, because JSON has no type for them: dates and times are the usual case ([Strict Mode § As a validation parameter](https://docs.pydantic.dev/latest/concepts/strict_mode/#as-a-validation-parameter)). The same date, strict, in each form:

```
D.model_validate({"date": "2026-12-25"}, strict=True)         ->  {'type': 'date_type', 'loc': ('date',), 'msg': 'Input should be a valid date', ...}
D.model_validate_json('{"date": "2026-12-25"}', strict=True)  ->  D(date=datetime.date(2026, 12, 25))
```

Code that parses JSON with `json.loads` first and then validates the Python result takes the stricter path, so a strict date field rejects every date it reads.

**Set strictness at the narrowest level that is right (define).** It can be set on a field, on the model with `ConfigDict(strict=True)`, or on one validation call with `strict=True`; a field's own setting overrides the model's ([Strict Mode § As a configuration value](https://docs.pydantic.dev/latest/concepts/strict_mode/#as-a-configuration-value)). With the model strict and `age: int = Field(strict=False)`, `{"name": "Ann", "age": "18"}` passes as `age=18`, and `{"name": 5, ...}` fails with `string_type` at `('name',)`. A whole-call `strict=True` is strict everywhere, including fields whose lax conversion was intended.

## In this repo

The repo validates lax everywhere except the one field where a converted value would be wrong without any error: a rubric grade. `Grade.grade` is `Annotated[int, Field(ge=0, le=3, strict=True)]  # strict: true and "2" are not grades` (`6c3f50b:learning_curve/models.py:L149`).

### Map

| Field | Code | Mode |
|---|---|---|
| `Grade.grade` | `6c3f50b:learning_curve/models.py:L149` | Strict, 0 to 3. |
| Everything else | `Strict` (`6c3f50b:learning_curve/models.py:L10-13`) | Lax: the class name means "no extra keys", not strict mode. |
| Input form | `load` (`6c3f50b:learning_curve/cli.py:L31`) | `json.loads`, then `validate_python`: the Python form. |

### Traced flow: a grade written as `true`

1. **Input form.** A skill stages a concept whose rubric has `"usage": {"reason": "...", "grade": true}`. `load` parses it with `json.loads` and validates the Python result (`6c3f50b:learning_curve/cli.py:L31`), so `true` arrives as Python `True`. Because the input is the Python form, a whole-call `strict=True` would also reject every `Decision.date`, which arrives as a string.
2. **Type check.** `Grade.grade` is strict, so `True` fails with `int_type` at a `loc` such as `[0, "rubric", "usage", "grade"]`; lax mode would have turned it into `1`.
3. **Result.** The error goes back to the model, which writes a number. Three of the four grades feed `importance` (`6c3f50b:learning_curve/models.py:L160-163`), so a converted `true` would have moved the note's rank without any error.

Notes: [Pydantic's lax mode coerces "2" and true to ints](../../concepts/pydantic-s-lax-mode-coerces-2-and-true-to-ints.md), [`bool` is a subclass of `int`](../../concepts/bool-is-a-subclass-of-int.md)

## Footnotes

- `Strict` names the base class for `extra="forbid"`, which is not Pydantic's strict mode; the two are independent settings.
- Strict JSON input still rejects a string for an integer: `model_validate_json('{"grade": "2"}')` against the strict field fails with `int_type`, the same as the Python form.

## Sources

- [Strict Mode](https://docs.pydantic.dev/latest/concepts/strict_mode/#_top), accessed 2026-12-27
- [Conversion Table](https://docs.pydantic.dev/latest/concepts/conversion_table/#_top), accessed 2026-12-27
- [Strict Mode § At the field level](https://docs.pydantic.dev/latest/concepts/strict_mode/#at-the-field-level), accessed 2026-12-27
- [Strict Mode § As a validation parameter](https://docs.pydantic.dev/latest/concepts/strict_mode/#as-a-validation-parameter), accessed 2026-12-27
- [Strict Mode § As a configuration value](https://docs.pydantic.dev/latest/concepts/strict_mode/#as-a-configuration-value), accessed 2026-12-27
