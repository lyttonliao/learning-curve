# Strict vs lax

## The concept

By default Pydantic coerces: "you can pass the string '123' as the input for the int number type, and it will be converted to the value 123" ([Strict Mode](https://docs.pydantic.dev/latest/concepts/strict_mode/#_top)). That is lax mode, useful where input arrives as text: URL parameters, headers, environment variables. Strict mode errors instead of coercing; "most of the time, strict mode will only allow instances of the type".

Strict can be set for a whole validation call ([§ As a validation parameter](https://docs.pydantic.dev/latest/concepts/strict_mode/#as-a-validation-parameter)), for a model in its configuration, or for one field with `Field(strict=True)` ([Strict Mode § At the field level](https://docs.pydantic.dev/latest/concepts/strict_mode/#at-the-field-level)). A strict field stays strict even when the rest of the model is validated in lax mode:

```
age: int = Field(strict=True)
User(name='John', age='42')   # error: Input should be a valid integer
```

Choose per field, by asking what a coerced value would mean. An HTTP query string `"42"` meant 42. A model's JSON `"2"` or `true` where a number belongs means the model misread the task, and coercing hides that.

## In this repo

### Map

| Field | Code | Mode |
|---|---|---|
| `Grade.grade` | `de2a08d:learning_curve/models.py:L149` | Strict, 0 to 3. |
| Everything else | `Strict` (`de2a08d:learning_curve/models.py:L10-13`) | Lax: the name means "no extra keys", not strict mode. |

### Traced flow: a grade written as `true`

1. The model fills a rubric and writes `"usage": {"reason": "...", "grade": true}`.
2. The field is strict (`de2a08d:learning_curve/models.py:L149`):

   ```
   grade: Annotated[int, Field(ge=0, le=3, strict=True)]  # strict: true and "2" are not grades
   ```

   In lax mode `true` would coerce to `1` and pass `ge=0, le=3`. Strict, it fails with `int_type`.
3. The error goes back to the model, which writes a real number. The field's comment gives the rule: `true` and `"2"` are not grades (`de2a08d:learning_curve/models.py:L149`). Three of the four grades feed `importance` (`de2a08d:learning_curve/models.py:L160-163`), so a coerced `true` would move a note's rank.

## Footnotes

- `Strict` names the base class for `extra="forbid"`, which is not Pydantic's strict mode; the two are independent settings.
- Whole-payload strict mode would reject every date. `load` calls `validate_python` on the result of `json.loads` (`de2a08d:learning_curve/cli.py:L40`), so `Decision.date` arrives as a Python string, and strict mode accepts date strings only when validating JSON directly ([§ As a validation parameter](https://docs.pydantic.dev/latest/concepts/strict_mode/#as-a-validation-parameter)).

## Sources

- [Strict Mode](https://docs.pydantic.dev/latest/concepts/strict_mode/#_top), accessed 2026-12-18
- [Strict Mode § As a validation parameter](https://docs.pydantic.dev/latest/concepts/strict_mode/#as-a-validation-parameter), accessed 2026-12-18
- [Strict Mode § At the field level](https://docs.pydantic.dev/latest/concepts/strict_mode/#at-the-field-level), accessed 2026-12-18
