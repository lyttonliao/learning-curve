# Models and types

## The concept

Data that enters a program from outside, such as a request body, a config file or a language model's JSON, arrives as plain dicts, lists and strings. The type hints in your code say nothing about it: a function annotated `grade: int` will run on `"high"` and fail somewhere later, far from the input that caused it.

### What a model is

A Pydantic model is a class that describes one shape of data and checks data against it. You write the shape as annotated class attributes, and each one becomes a field ([Models § Basic model usage](https://docs.pydantic.dev/latest/concepts/models/#basic-model-usage)). Its life has four stages:

1. **Define.** When Python creates the class, Pydantic reads the annotations and builds a validator from them. A field with no default is required; a field with a default is optional.
2. **Validate (in).** `Model.model_validate(data)` takes a dict, `Model.model_validate_json(text)` takes raw JSON, and `Model(**kwargs)` takes keyword arguments in code. All three run the same validator: each field's value is converted to the field's type if it can be, then checked, and nested models are validated the same way ([Models § Validating data](https://docs.pydantic.dev/latest/concepts/models/#validating-data)).
3. **Use.** The result is either an instance whose fields have their declared types, or one `ValidationError` that lists every fault. Pydantic guarantees the output, not the input ([Models § Validation](https://docs.pydantic.dev/latest/concepts/models/#validation)): code that holds an instance does not check it again.
4. **Dump (out).** `model_dump()` turns the instance back into plain Python data, `model_dump_json()` into JSON text ([Serialization § model.model_dump()](https://docs.pydantic.dev/latest/concepts/serialization/#modelmodel_dump)), and `Model.model_json_schema()` describes the shape for whoever writes the data (see [Schema export](schema-export.md)).

The pattern that follows: validate once where data enters, pass instances inside, dump where data leaves.

A model with a nested model and a list, written and used:

```
class Source(BaseModel):
    kind: Literal["code", "doc"]
    ref: str

class Note(BaseModel):
    title: str
    grade: int
    sources: list[Source]
    tags: list[str] = []

note = Note.model_validate(
    {"title": "Fixtures", "grade": "2", "sources": [{"kind": "code", "ref": "a.py"}]}
)
note
note.model_dump_json()
```

```
Note(title='Fixtures', grade=2, sources=[Source(kind='code', ref='a.py')], tags=[])
{"title":"Fixtures","grade":2,"sources":[{"kind":"code","ref":"a.py"}],"tags":[]}
```

The string `"2"` became the integer `2`, the inner dict became a `Source` instance, and the missing `tags` took its default. (When a string should not count as an integer is the subject of [Strict vs lax](strict-vs-lax.md).) Bad input fails as a whole, with one entry per fault:

```
Note.model_validate({"title": "Fixtures", "grade": "high", "sources": [{"kind": "pr"}]})
```

```
{'type': 'int_parsing', 'loc': ('grade',), 'msg': 'Input should be a valid integer, unable to parse string as an integer', ...}
{'type': 'literal_error', 'loc': ('sources', 0, 'kind'), 'msg': "Input should be 'code' or 'doc'", ...}
{'type': 'missing', 'loc': ('sources', 0, 'ref'), 'msg': 'Field required', ...}
```

**What a dataclass does not do.** A `@dataclass` reads the same annotations but only to generate `__init__`; it stores whatever it is given, so `N(grade="high")` returns `N(grade='high')`. A `TypedDict` is checked only by mypy and does not exist at runtime. Both suit data your own code builds; a model suits data you did not write ([Why use Pydantic § Dataclasses, TypedDicts, and more](https://docs.pydantic.dev/latest/why/#dataclasses-typeddict-more)).

### Rules

**Required means "has no default", not "cannot be None".** `misconception: str | None` allows `None` but still requires the key; `{}` fails with `{'type': 'missing', 'loc': ('misconception',), ...}`. Write `str | None = None` for a key that may be left out.

**Constraints belong to the type, so name a constrained type once.** `Field(...)` adds checks beyond the type, such as `min_length`, `ge` or `pattern` ([Fields § Field constraints](https://docs.pydantic.dev/latest/concepts/fields/#field-constraints)). `NonEmpty = Annotated[str, Field(min_length=1)]` is still `str` to mypy, and carries its constraint to every field that uses the name ([Fields § The annotated pattern](https://docs.pydantic.dev/latest/concepts/fields/#the-annotated-pattern)).

**Validation recurses, and `loc` is the path to the fault.** Each nested model or list item adds one step to `loc`, as `('sources', 0, 'kind')` above shows ([Error Handling](https://docs.pydantic.dev/latest/errors/errors/#_top)). For a top-level shape that is not a model, such as `list[Note]`, `TypeAdapter(list[Note]).validate_python(data)` gives the same pass and the same errors, with the list index first ([Type Adapter](https://docs.pydantic.dev/latest/concepts/type_adapter/#parsing-data-into-a-specified-type)).

**Unknown keys are dropped by default, so forbid them at a boundary.** The validator checks only declared fields. `{"title": "x", "grade": 1, "sources": [], "tagz": ["a"]}` returns `Note(..., tags=[])`: the typo's value is lost without an error. `model_config = ConfigDict(extra="forbid")` makes the same input fail with `extra_forbidden` at `('tagz',)`, ([Models § Extra data](https://docs.pydantic.dev/latest/concepts/models/#extra-data)), and subclasses inherit the setting ([Configuration § Change behaviour globally](https://docs.pydantic.dev/latest/concepts/config/#change-behaviour-globally)).

**The guarantee holds at validation, not after.** `note.grade = "high"` succeeds, and so does `note.model_copy(update={"grade": "high"})` ([Models § Model copy](https://docs.pydantic.dev/latest/concepts/models/#model-copy)): neither runs the validator. `ConfigDict(validate_assignment=True)` makes assignment validate; otherwise, treat an instance as valid only as it came out of validation.

## In this repo

Skills write JSON; the CLIs validate it before anything reaches disk. In this repo every model extends one base that forbids unknown keys: `model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)` (`6c3f50b:learning_curve/models.py:L13`).

### Map

| Piece | Code | Job |
|---|---|---|
| Base | `Strict` (`6c3f50b:learning_curve/models.py:L10-13`) | `extra="forbid"`, trimmed strings; every model extends it. |
| Reusable types | `NonEmpty`, `Slug`, `Status` (`6c3f50b:learning_curve/models.py:L16-20`) | A constraint once, used on many fields. |
| Records | `Decision` (`6c3f50b:learning_curve/models.py:L109-120`), `Concept` (`6c3f50b:learning_curve/models.py:L170-184`) | The shapes skills stage. |
| Nested | `Option`, `Source`, `Grade`, `Rubric` | Parts of a record, each its own model. |
| In | `load` (`6c3f50b:learning_curve/cli.py:L23-38`) | Reads JSON, validates it with a `TypeAdapter`, turns a `ValidationError` into a list of errors. |
| Out | `render_concept` (`6c3f50b:learning_curve/concept.py:L19-21`), `validate` (`6c3f50b:learning_curve/validate.py:L54`) | Dump instances into a note's front matter, or as JSON. |

### Traced flow: a batch of concepts through `notes`

1. **Define.** `Concept`'s fields (`6c3f50b:learning_curve/models.py:L173-184`), abridged:

   ```
   title: NonEmpty
   kind: Literal["concept", "tradeoff", "debug"]
   rubric: Rubric
   sources: Annotated[list[Source], Field(min_length=1)]
   misconception: NonEmpty | None = None
   ```

   `rubric` and `sources` are nested models; `misconception` may be left out because it has a default; `sources` needs at least one item, so a note without evidence fails here.

2. **Validate.** `notes` calls `load(TypeAdapter(list[Concept]), args.file, context=context)` (`6c3f50b:learning_curve/notes.py:L36`). `load` parses the JSON and runs `adapter.validate_python` (`6c3f50b:learning_curve/cli.py:L31`). One call validates the whole batch, so an error's `loc` reads like `[2, "sources", 0]`: the third concept, its first source.

3. **Fail as a list.** On a `ValidationError`, `load` raises `PayloadError(e.errors(include_url=False, include_context=False))` (`6c3f50b:learning_curve/cli.py:L36-38`), and `notes` prints that list as JSON and exits 1 (`6c3f50b:learning_curve/notes.py:L37-38`). The skill that wrote the payload reads the list and fixes every fault in one retry.

4. **Use.** From here `notes` works with `Concept` instances, and its further checks need run state only, such as a missing `--session` (`6c3f50b:learning_curve/notes.py:L40-44`); it never rechecks a field's type.

5. **Dump, and validate again on the way back in.** Writing a note dumps the nested models into its front matter: `json.dumps(concept.rubric.model_dump(), ensure_ascii=False)` (`6c3f50b:learning_curve/concept.py:L19`). Reading the note later validates them again with `Rubric.model_validate(...)` (`6c3f50b:learning_curve/concept.py:L55-56`), because a file on disk is outside data too.

Notes: [`extra="forbid"` turns a hallucinated key into an error](../../concepts/extra-forbid-turns-a-hallucinated-key-into-an-error.md), [A `Literal` type rejects other values with no validator](../../concepts/a-literal-type-rejects-other-values-with-no-validator.md), [`Annotated` attaches constraints without changing the type](../../concepts/annotated-attaches-constraints-without-changing-the-type.md), [TypeAdapter validates types that are not models](../../concepts/typeadapter-validates-types-that-are-not-models.md), [A computed field is dumped; a property is not](../../concepts/a-computed-field-is-dumped-a-property-is-not.md)

## Footnotes

- A `pattern` constraint matches anywhere in the string unless anchored: `Field(pattern=r"[a-z]+")` accepts `"Hello World!"`. Both repo patterns use `^…$` (`6c3f50b:learning_curve/models.py:L17-19`).
- A union adds the failing branch to `loc`: `"rejected"` against `Status` fails as `('status', "literal['provisional','accepted']")` and `('status', 'constrained-str')`.
- A mutable default such as `tags: list[str] = []` is safe on a model: each instance gets its own copy ([Fields § Mutable default values](https://docs.pydantic.dev/latest/concepts/fields/#mutable-default-values)). The repo writes `Field(default_factory=list)` (`6c3f50b:learning_curve/models.py:L180`).
- `Rubric.importance` is a `@property`, not a field (`6c3f50b:learning_curve/models.py:L160-163`), so it is computed from the rubric and left out of dumps ([ADR 0041](../../decisions/0041-compute-importance-as-a-property-not-a-computed-field.md)).
- The update merge uses `model_copy(update=...)` only on values that already passed (`6c3f50b:learning_curve/concept.py:L112-120`, [ADR 0044](../../decisions/0044-merge-an-update-s-session-lists-in-code-after-validation.md)).
- A field named `date` would shadow the `date` type in the class body, so the module imports `datetime as dt` and writes `date: dt.date` (`6c3f50b:learning_curve/models.py:L3`, `6c3f50b:learning_curve/models.py:L113`).

## Sources

- [Models § Basic model usage](https://docs.pydantic.dev/latest/concepts/models/#basic-model-usage), accessed 2026-12-27
- [Models § Validating data](https://docs.pydantic.dev/latest/concepts/models/#validating-data), accessed 2026-12-27
- [Models § Validation](https://docs.pydantic.dev/latest/concepts/models/#validation), accessed 2026-12-27
- [Serialization § model.model_dump()](https://docs.pydantic.dev/latest/concepts/serialization/#modelmodel_dump), accessed 2026-12-27
- [Why use Pydantic § Dataclasses, TypedDicts, and more](https://docs.pydantic.dev/latest/why/#dataclasses-typeddict-more), accessed 2026-12-27
- [Fields § Field constraints](https://docs.pydantic.dev/latest/concepts/fields/#field-constraints), accessed 2026-12-25
- [Fields § The annotated pattern](https://docs.pydantic.dev/latest/concepts/fields/#the-annotated-pattern), accessed 2026-12-25
- [Fields § Mutable default values](https://docs.pydantic.dev/latest/concepts/fields/#mutable-default-values), accessed 2026-12-27
- [Error Handling](https://docs.pydantic.dev/latest/errors/errors/#_top), accessed 2026-12-25
- [Type Adapter § Parsing data into a specified type](https://docs.pydantic.dev/latest/concepts/type_adapter/#parsing-data-into-a-specified-type), accessed 2026-12-25
- [Models § Extra data](https://docs.pydantic.dev/latest/concepts/models/#extra-data), accessed 2026-12-25
- [Configuration § Change behaviour globally](https://docs.pydantic.dev/latest/concepts/config/#change-behaviour-globally), accessed 2026-12-25
- [Models § Model copy](https://docs.pydantic.dev/latest/concepts/models/#model-copy), accessed 2026-12-25
