# Models and types

## The concept

A Pydantic model is a class whose annotated attributes are fields. Validating input against it checks each field's type and constraints and returns an instance. Constraints narrow a type: `Field(gt=0)` on an `int`, `Field(max_length=3)` on a `str` ([Fields § Field constraints](https://docs.pydantic.dev/latest/concepts/fields/#field-constraints)). The annotated pattern, `Annotated[str, Field(min_length=1)]`, packages a type with its constraints so one name can be reused across fields ([Fields § The annotated pattern](https://docs.pydantic.dev/latest/concepts/fields/#the-annotated-pattern)).

Extra keys, ones that match no field, are **ignored by default**: `Model(x=1, y='a')` validates and drops `y`. The `extra` setting changes that to `'forbid'` (an error) or `'allow'` (kept) ([Models § Extra data](https://docs.pydantic.dev/latest/concepts/models/#extra-data)). Configuration such as `extra` goes in `model_config` ([Configuration § Configuration on Pydantic models](https://docs.pydantic.dev/latest/concepts/config/#configuration-on-pydantic-models)), and a subclass inherits it, so one parent class can set a rule for every model ([§ Change behaviour globally](https://docs.pydantic.dev/latest/concepts/config/#change-behaviour-globally)).

A model can only validate a model. To validate `list[Model]` or a plain type, wrap it in a `TypeAdapter`, which offers validation, serialization and schema generation for any type ([Type Adapter § Parsing data into a specified type](https://docs.pydantic.dev/latest/concepts/type_adapter/#parsing-data-into-a-specified-type)).

Example: with the default `extra='ignore'`, a model that writes `"why_it_came_upp"` (a typo) passes validation with the real field empty, if that field has a default. With `'forbid'`, the typo is an error naming the key.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Base | `Strict` (`de2a08d:learning_curve/models.py:L10-13`) | `extra="forbid"`, trimmed strings; every model extends it. |
| Reusable types | `NonEmpty`, `Slug`, `Status` (`de2a08d:learning_curve/models.py:L16-20`) | A constraint once, used on many fields. |
| Records | `Decision` (`de2a08d:learning_curve/models.py:L109-120`), `Concept` (`de2a08d:learning_curve/models.py:L170-185`) | The shapes skills stage. |
| Nested | `Option`, `Source`, `Grade`, `Rubric` | Parts of a record, each its own model. |
| Lists | `TypeAdapter(list[Concept])` (`de2a08d:learning_curve/notes.py:L35`) | Validate a whole batch at once. |

### Traced flow: what a `Concept` accepts

1. Reusable constrained types (`de2a08d:learning_curve/models.py:L16-20`):

   ```
   NonEmpty = Annotated[str, Field(min_length=1)]
   Slug = Annotated[str, Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")]
   Status = (
       Literal["provisional", "accepted"] | Annotated[str, Field(pattern=r"^superseded-by-\d{4}$")]
   )
   ```

   `Status` is a union: one of two literals, or a string matching `superseded-by-NNNN`.

2. The fields (`de2a08d:learning_curve/models.py:L173-185`), abridged:

   ```
   title: NonEmpty
   kind: Literal["concept", "tradeoff", "debug"]
   explanation: Annotated[str, Field(min_length=1, max_length=600)]
   ...
   sources: Annotated[list[Source], Field(min_length=1)]
   alternatives: list[Option] = Field(default_factory=list)
   misconception: NonEmpty | None = None
   updates: Slug | None = None  # slug of the note this concept recurs in
   ```

   `Literal` limits `kind` to three strings. `sources` needs at least one item: a note without evidence fails here, before any custom rule runs. `default_factory=list` gives each instance its own empty list.

3. `Strict` turns the default `extra='ignore'` into `'forbid'`, and `str_strip_whitespace` trims every string, so `" "` fails `min_length=1` (`de2a08d:learning_curve/models.py:L13`).

4. `notes` validates the whole batch with `TypeAdapter(list[Concept])` (`de2a08d:learning_curve/notes.py:L35`). One call returns every error across every concept, each with a `loc` such as `[2, "sources", 0]`: the third concept, its first source.

## Footnotes

- `importance` is a `@property`, not a field (`de2a08d:learning_curve/models.py:L160-163`), so it is computed from the rubric and left out of dumps ([ADR 0041](../../decisions/0041-compute-importance-as-a-property-not-a-computed-field.md)).

## Sources

- [Fields § Field constraints](https://docs.pydantic.dev/latest/concepts/fields/#field-constraints), accessed 2026-12-18
- [Fields § The annotated pattern](https://docs.pydantic.dev/latest/concepts/fields/#the-annotated-pattern), accessed 2026-12-18
- [Models § Extra data](https://docs.pydantic.dev/latest/concepts/models/#extra-data), accessed 2026-12-18
- [Configuration § Configuration on Pydantic models](https://docs.pydantic.dev/latest/concepts/config/#configuration-on-pydantic-models), accessed 2026-12-18
- [Configuration § Change behaviour globally](https://docs.pydantic.dev/latest/concepts/config/#change-behaviour-globally), accessed 2026-12-18
- [Type Adapter § Parsing data into a specified type](https://docs.pydantic.dev/latest/concepts/type_adapter/#parsing-data-into-a-specified-type), accessed 2026-12-18
