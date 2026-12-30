# Evolving stored data

## The concept

A pipeline's schema changes after its first real run: a new grade, a renamed key, a dropped level. The records already on disk were written under the old schema. In a model pipeline they are also expensive to recreate, because each one cost a model call on an input that may no longer exist. A schema change that makes those records unreadable either forces a full re-extraction or quietly loses data.

### What schema evolution is

**Schema evolution** is changing the shape of stored data while keeping the records already written readable. A change is **backward-compatible** when the new reader accepts old records, as with an optional field. It is incompatible when old records fail the new reader, as with a new required field, a rename, or a narrower set of values.

An incompatible change is made safe by splitting it into phases. Database tools show the pattern in its plainest form, adding a required column in three steps:

1. **Expand.** Add the column so that old rows stay valid. `ADD COLUMN` without a constraint stores NULL for existing rows, "In neither case is a rewrite of the table required" ([PostgreSQL ALTER TABLE § Notes](https://www.postgresql.org/docs/current/sql-altertable.html#SQL-ALTERTABLE-NOTES)). New writers fill the column.
2. **Migrate.** Backfill every old row.
3. **Contract.** Make the column required. `SET NOT NULL` "may only be applied to a column provided none of the records in the table contain a NULL value for the column", which it checks "by scanning the entire table" ([§ SET / DROP NOT NULL](https://www.postgresql.org/docs/current/sql-altertable.html#SQL-ALTERTABLE-DESC-SET-DROP-NOT-NULL)).

The same phases apply to records in files read through a validating model. As an example, two notes were stored before a `level` field existed. A reader that requires `level` at once fails on the first old record. The phased version reads both, backfills them, and only then requires the field:

```
1 errors: ('level',) missing
expand reads: [('Anchor a regex', None), ('Reject unknown keys', None)]
contract reads: [1, 1]
```

**What editing the model class does not do.** Changing a Pydantic model or a TypeScript type changes the reader. It leaves the records on disk exactly as they were. The type checker passes, the tests pass on fresh fixtures, and the first real load fails.

### Rules

**Expand, migrate, contract; never contract first.** Make the reader accept both shapes, move every record to the new shape, then remove the old shape. Each step can be shipped and checked on its own, and a failure in the middle leaves records readable.

**Change the schema before the data exists, whenever you can.** A rename or a new required field is free while no records use it. Once records exist, the same change needs a migration of every one. Settle the fields a pipeline will need, such as a classification or a grade, before its first batch run rather than after it.

**Store the model's inputs to a derived value, not only the value.** If records keep only a computed score, changing the formula means calling the model again on every original input. If they keep the per-question answers, a new formula is a recompute in code (see [Code vs model](code-vs-model.md)). A stored copy of the derived value goes stale when the formula changes, so readers must recompute it, not trust it.

**Narrowing a set of values is a migration too.** Removing an allowed value, such as a top grade, makes every record that holds it invalid. Map the old value to a new one in a migration, and keep a backup of what was mapped, since the mapping loses information.

**Validate on read, and say which record failed.** A reader that validates each record as it loads it finds a stale record at once and can name the file. A reader that trusts the shape fails later, far from the cause, or silently uses a missing field as empty.

## In this repo

Notes and ADRs are Markdown files with JSON frontmatter, read back through the same Pydantic models that validated them on the way in. The repo-wide convention is that every frontmatter value is JSON, so a reader parses it with `json.loads` and validates it with the model (`6c3f50b:learning_curve/concept.py:L55-56`). A schema change therefore fails loudly on the first stale note.

### Map

| Evolution step | Code |
|---|---|
| Reader validates the stored rubric | `read_front` (`6c3f50b:learning_curve/concept.py:L42-62`) |
| Inputs kept, derived value a copy | `importance:` and `rubric:` both written (`6c3f50b:learning_curve/concept.py:L18-19`) |
| Rubric shape | `Rubric` with four `Grade` fields (`6c3f50b:learning_curve/models.py:L152-158`) |

### Traced flow: adding `level` to 143 notes

1. **Expand.** Commit `a31abf3` added the `level` grade to `Rubric`, so extractors started writing it. At that point the 143 notes on disk had no `level`.
2. **Migrate.** Commit `65f1cbd` backfilled `rubric.level` on all 143 notes from grader run 6's grades (see [Inter-rater agreement](../evaluating-llm-output/inter-rater-agreement.md)).
3. **Contract.** Commit `9e56dd1` then made `read_front` validate the rubric with `level` required: "Contract step after the 143-note backfill: a note without level now fails to load". Requiring it first would have made each of the 143 notes raise `ValidationError` in every command that reads notes.

Keeping the inputs was an earlier decision. Decision: **store the rubric answers in the note, keeping importance as a readable copy** ([ADR 0046](../../decisions/0046-store-the-rubric-answers-in-the-note-keeping-importance-as-a.md)). Notes first stored only the computed importance, so reordering the levels "would need re-extracting every session". The options were importance only, rubric plus importance, and rubric only. The tradeoff accepted: `importance:` in the file "goes stale after an order change, so code must recompute it from `rubric`".

Narrowing came later. Commit `a13d7b0` removed the fourth level, `staff`. Notes graded 3 were mapped to 2, with a backup of the staged notes kept before the mapping.

Notes: [Add a required field in two steps: backfill old data, then require it (expand, then contract)](../../concepts/add-a-required-field-in-two-steps-backfill-old-data-then-req.md), [Rename a stored field before any data uses it; after that, every record needs a migration](../../concepts/change-a-stored-field-s-shape-before-any-data-uses-it.md), [Quote YAML frontmatter strings with `json.dumps`](../../concepts/quote-yaml-frontmatter-strings-with-json-dumps.md), [Persist a derived value's inputs, not only its output](../../concepts/persist-a-derived-value-s-inputs-not-only-its-output.md)

## Footnotes

- Martin Fowler names the same three phases "parallel change", or expand and contract, for any interface. His page has no section anchors, so it is named here rather than cited.
- The PostgreSQL pages cited are for the current version (19).

## Sources

- [PostgreSQL ALTER TABLE § Notes](https://www.postgresql.org/docs/current/sql-altertable.html#SQL-ALTERTABLE-NOTES), accessed 2026-12-29
- [PostgreSQL ALTER TABLE § SET / DROP NOT NULL](https://www.postgresql.org/docs/current/sql-altertable.html#SQL-ALTERTABLE-DESC-SET-DROP-NOT-NULL), accessed 2026-12-29
