# Strict vs lax

## The concept

A model filling a rubric writes `true` where a grade from 0 to 3 belongs. The field is typed `int`, yet the payload passes.

By default the type check converts: for each input type it accepts, a field's type has a conversion to its own type, and validation applies it before any constraint runs. That is lax mode ([Strict Mode](https://docs.pydantic.dev/latest/concepts/strict_mode/#_top)); the [Conversion Table](https://docs.pydantic.dev/latest/concepts/conversion_table/#_top) lists every pair. Three inputs against `grade: Annotated[int, Field(ge=0, le=3)]`:

```
{"grade": True}   ->  Lax(grade=1)
{"grade": "2"}    ->  Lax(grade=2)
{"grade": 2.0}    ->  Lax(grade=2)
```

`True` became `1`, and `1` passed the range check. The constraint never saw the boolean.

**Where a converted value would hide a mistake, make the field strict.** Strict mode skips the conversion and accepts, for Python input, only instances of the type; `Field(strict=True)` sets it for one field, even when the rest of the model is lax ([Strict Mode § At the field level](https://docs.pydantic.dev/latest/concepts/strict_mode/#at-the-field-level)). The same `True` against a strict `grade`:

```
{'type': 'int_type', 'loc': ('grade',), 'msg': 'Input should be a valid integer', 'input': True}
```

Choose per field by asking what the converted value would mean. A query-string `"42"` meant 42. A model's `true` where a number belongs means it misread the task.

**Strictness depends on the input's form, so whole-call strict can reject good data.** `strict=True` on a validation call is strict everywhere ([§ As a validation parameter](https://docs.pydantic.dev/latest/concepts/strict_mode/#as-a-validation-parameter)). JSON has no date type, so strict mode still parses a date string when it validates JSON text, but not when it validates a Python `str`:

```
D.model_validate({"date": "2026-12-25"}, strict=True)       ->  date_type error
D.model_validate_json('{"date": "2026-12-25"}', strict=True)  ->  D(date=datetime.date(2026, 12, 25))
```

This repo reads JSON with `json.loads` and validates the Python result (`6c3f50b:learning_curve/cli.py:L31`), so whole-call strict would reject every `Decision.date`. One field is strict instead: `grade: Annotated[int, Field(ge=0, le=3, strict=True)]  # strict: true and "2" are not grades` (`6c3f50b:learning_curve/models.py:L149`).

## In this repo

### Map

| Field | Code | Mode |
|---|---|---|
| `Grade.grade` | `6c3f50b:learning_curve/models.py:L149` | Strict, 0 to 3. |
| Everything else | `Strict` (`6c3f50b:learning_curve/models.py:L10-13`) | Lax: the class name means "no extra keys", not strict mode. |

### Traced flow: a grade written as `true`

1. The model fills a rubric and writes `"usage": {"reason": "...", "grade": true}`.
2. `notes` validates the batch; `Grade.grade` is strict, so `true` fails with `int_type` at a `loc` such as `[0, "rubric", "usage", "grade"]`.
3. The error goes back to the model, which writes a number. Three of the four grades feed `importance` (`6c3f50b:learning_curve/models.py:L160-163`), so a converted `true` would have moved the note's rank without any error.

## Footnotes

- `Strict` names the base class for `extra="forbid"`, which is not Pydantic's strict mode; the two are independent settings.

## Sources

- [Strict Mode](https://docs.pydantic.dev/latest/concepts/strict_mode/#_top), accessed 2026-12-25
- [Conversion Table](https://docs.pydantic.dev/latest/concepts/conversion_table/#_top), accessed 2026-12-25
- [Strict Mode § At the field level](https://docs.pydantic.dev/latest/concepts/strict_mode/#at-the-field-level), accessed 2026-12-25
- [Strict Mode § As a validation parameter](https://docs.pydantic.dev/latest/concepts/strict_mode/#as-a-validation-parameter), accessed 2026-12-25
