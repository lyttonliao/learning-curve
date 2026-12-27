# Models and types

## The concept

A model's payload can misspell a key, leave out a field, or put a list where a string belongs. One call has to reject all of it, and say where each fault is.

A Pydantic model is a class whose annotated attributes are fields; each field is a type plus optional constraints, such as `Field(min_length=1)` ([Fields § Field constraints](https://docs.pydantic.dev/latest/concepts/fields/#field-constraints)). Validation checks the fields the class declares, and only those. A key the class does not declare is, by default, dropped ([Models § Extra data](https://docs.pydantic.dev/latest/concepts/models/#extra-data)):

```
class Loose(BaseModel):
    why: str = ""

Loose.model_validate({"whyy": "typo"})
```

```
Loose(why='')
```

The payload's only value went into a misspelled key. The model never declared `whyy`, so validation never looked at it, and the real field took its default.

**Unknown keys: forbid them.** `extra="forbid"` in the class's `model_config` makes an undeclared key an error, and every subclass inherits the setting ([Configuration § Change behaviour globally](https://docs.pydantic.dev/latest/concepts/config/#change-behaviour-globally)). The same payload against a forbidding copy of `Loose`:

```
{'type': 'extra_forbidden', 'loc': ('whyy',), 'msg': 'Extra inputs are not permitted', 'input': 'typo'}
```

**Every field is checked, so every error comes back at once, each with its path.** `loc` starts at the field and adds one item per level: a list index, a nested field ([Error Handling](https://docs.pydantic.dev/latest/errors/errors/#_top)). `TypeAdapter` validates a type that is not a model, such as `list[Model]` ([Type Adapter](https://docs.pydantic.dev/latest/concepts/type_adapter/#parsing-data-into-a-specified-type)). Three items, each validated against a model with one field, `grade: Annotated[int, Field(ge=0, le=3)]`:

```
TypeAdapter(list[Item]).validate_python([{"grade": 1}, {"grade": 9}, {}])
```

```
{'type': 'less_than_equal', 'loc': (1, 'grade'), 'msg': 'Input should be less than or equal to 3', 'input': 9}
{'type': 'missing', 'loc': (2, 'grade'), 'msg': 'Field required', 'input': {}}
```

A union adds one more item to `loc`: the branch that failed. The repo's `Status` is one of two literals or a `superseded-by-NNNN` string, and `"rejected"` fails both, once per branch:

```
{'type': 'literal_error', 'loc': ('status', "literal['provisional','accepted']"), ...}
{'type': 'string_pattern_mismatch', 'loc': ('status', 'constrained-str'), ...}
```

**A constraint is part of the type, so name it once.** `Annotated[str, Field(min_length=1)]` is still `str` to mypy, and carries the constraint wherever the name is used ([Fields § The annotated pattern](https://docs.pydantic.dev/latest/concepts/fields/#the-annotated-pattern)).

**A `pattern` constraint matches anywhere in the string, so anchor it.** Without `^…$`, one matching character is enough:

```
class Pat(BaseModel):
    slug: Annotated[str, Field(pattern=r"[a-z]+")]

Pat.model_validate({"slug": "Hello World!"})
```

```
Pat(slug='Hello World!')
```

In this repo every model extends one base that forbids unknown keys: `model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)` (`6c3f50b:learning_curve/models.py:L13`).

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Base | `Strict` (`6c3f50b:learning_curve/models.py:L10-13`) | `extra="forbid"`, trimmed strings; every model extends it. |
| Reusable types | `NonEmpty`, `Slug`, `Status` (`6c3f50b:learning_curve/models.py:L16-20`) | A constraint once, used on many fields. |
| Records | `Decision` (`6c3f50b:learning_curve/models.py:L109-120`), `Concept` (`6c3f50b:learning_curve/models.py:L170-184`) | The shapes skills stage. |
| Nested | `Option`, `Source`, `Grade`, `Rubric` | Parts of a record, each its own model. |
| Lists | `TypeAdapter(list[Concept])` (`6c3f50b:learning_curve/notes.py:L36`) | Validate a whole batch at once. |

### Traced flow: what a `Concept` accepts

1. Reusable constrained types (`6c3f50b:learning_curve/models.py:L16-20`):

   ```
   NonEmpty = Annotated[str, Field(min_length=1)]
   Slug = Annotated[str, Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")]
   Status = (
       Literal["provisional", "accepted"] | Annotated[str, Field(pattern=r"^superseded-by-\d{4}$")]
   )
   ```

   Both patterns are anchored. `Status` is a union, so its errors carry a branch in `loc`.

2. The fields (`6c3f50b:learning_curve/models.py:L173-184`), abridged:

   ```
   title: NonEmpty
   kind: Literal["concept", "tradeoff", "debug"]
   explanation: Annotated[str, Field(min_length=1, max_length=600)]
   ...
   sources: Annotated[list[Source], Field(min_length=1)]
   misconception: NonEmpty | None = None
   updates: Slug | None = None  # slug of the note this concept recurs in
   ```

   `Literal` limits `kind` to three strings, with no validator. `sources` needs at least one item: a note without evidence fails here, before any custom rule runs.

3. `Strict` turns the default of dropping unknown keys into an error, and `str_strip_whitespace` trims every string first, so `" "` fails `min_length=1` (`6c3f50b:learning_curve/models.py:L13`).

4. `notes` validates the whole batch with `TypeAdapter(list[Concept])` (`6c3f50b:learning_curve/notes.py:L36`). One call returns every error across every concept, each with a `loc` such as `[2, "sources", 0]`: the third concept, its first source.

## Footnotes

- `Rubric.importance` is a `@property`, not a field (`6c3f50b:learning_curve/models.py:L160-163`), so it is computed from the rubric and left out of dumps ([ADR 0041](../../decisions/0041-compute-importance-as-a-property-not-a-computed-field.md)).
- `model_copy(update=...)` sets fields without validating them ([Models § Model copy](https://docs.pydantic.dev/latest/concepts/models/#model-copy)); the update merge uses it only on values that already passed (`6c3f50b:learning_curve/concept.py:L112-120`, [ADR 0044](../../decisions/0044-merge-an-update-s-session-lists-in-code-after-validation.md)).
- A field named `date` would shadow the `date` type in the class body, so the module imports `datetime as dt` and writes `date: dt.date` (`6c3f50b:learning_curve/models.py:L3`, `6c3f50b:learning_curve/models.py:L113`).

## Sources

- [Fields § Field constraints](https://docs.pydantic.dev/latest/concepts/fields/#field-constraints), accessed 2026-12-25
- [Models § Extra data](https://docs.pydantic.dev/latest/concepts/models/#extra-data), accessed 2026-12-25
- [Configuration § Change behaviour globally](https://docs.pydantic.dev/latest/concepts/config/#change-behaviour-globally), accessed 2026-12-25
- [Error Handling](https://docs.pydantic.dev/latest/errors/errors/#_top), accessed 2026-12-25
- [Type Adapter § Parsing data into a specified type](https://docs.pydantic.dev/latest/concepts/type_adapter/#parsing-data-into-a-specified-type), accessed 2026-12-25
- [Fields § The annotated pattern](https://docs.pydantic.dev/latest/concepts/fields/#the-annotated-pattern), accessed 2026-12-25
- [Models § Model copy](https://docs.pydantic.dev/latest/concepts/models/#model-copy), accessed 2026-12-25
