# Updates and duplicates

## The concept

A pipeline that extracts records from a stream of inputs, such as sessions, tickets or documents, will see the same thing twice. Sometimes the same input arrives again after a retry. Sometimes a new input describes something already stored. Without a rule for each case, the store fills with near-copies, counts inflate, and a reader finds three notes that say the same thing in slightly different words.

### What the two duplicates are

There are two different kinds of duplicate, and each needs its own key.

**The same input twice.** A run fails halfway and is retried, or a queue delivers an item again. The fix is to make processing **idempotent**: running it twice has the same effect as running it once. Stripe's API does this with a key the client sends, "a unique key that the server uses to recognize subsequent retries of the same request", so a retry returns the first result instead of acting twice ([Stripe API § Idempotent requests](https://docs.stripe.com/api/idempotent_requests#api-section-idempotent_requests)). In a pipeline, the input's own id is that key.

**The same entity from a new input.** A second session teaches a concept a note already holds. Its input id is new, so no input key catches it. Matching records that "refer to the same entity" is **record linkage**, also called entity resolution ([Record linkage § Data preprocessing](https://en.wikipedia.org/wiki/Record_linkage#Data_preprocessing)). Linkage is **deterministic** when records match on identifiers that are the same ([§ Deterministic record linkage](https://en.wikipedia.org/wiki/Record_linkage#Deterministic_record_linkage)), and **probabilistic** ("fuzzy matching") when evidence from several fields is weighed ([§ Probabilistic record linkage](https://en.wikipedia.org/wiki/Record_linkage#Probabilistic_record_linkage)). When a model extracts the records, the model is the fuzzy matcher: it reads the existing titles and decides that a candidate is one of them.

Handling one candidate has four steps:

1. **Skip a seen input.** If the input id is already marked done, stop.
2. **Match.** The candidate either names an existing record or is new.
3. **Guard.** Check that the match is believable before merging anything.
4. **Merge or create.** Merge field by field into the existing record, or create a new one. A database does steps 2 and 4 in one statement: `INSERT ... ON CONFLICT DO UPDATE` "updates the existing row that conflicts with the row proposed for insertion" ([PostgreSQL INSERT § ON CONFLICT Clause](https://www.postgresql.org/docs/current/sql-insert.html#SQL-ON-CONFLICT)).

As an example, a small store holds notes by slug and keeps a set of processed input ids. Session `s1` is ingested twice. Then `s2` updates the same note, and `s3` claims to update it with a note from a different category:

```
s1: 1 notes
s1: already processed
s2: 1 notes
['s1#40', 's2#12']
ValueError: update to 'anchor-a-regex' would move it from 'Validation' to 'Error handling'
```

The retry of `s1` changed nothing. The update from `s2` merged its source into the existing note instead of creating a second note. The `s3` candidate was rejected: a different category suggests the model matched the wrong note, and merging it would mix one concept's sources into another.

**What a unique constraint does not do.** A unique index on the title stops an exact copy. It doesn't stop "Anchor a regex" and "Anchor validation regexes" from both being stored. Those differ in every identifier and agree only in meaning, and only a judgment step can match them.

### Rules

**Use one key per kind of duplicate.** The input id makes a retry harmless. The entity match folds a recurrence into the existing record. Neither one does the other's job: a session key cannot catch a concept that recurs in a new session, and a title match cannot stop the same session being processed twice.

**Make the match explicit, and check that it exists.** Show the model the list of existing ids and have it name its match in a field (`updates: anchor-a-regex`). Code then checks that the named record exists. A match left implicit, inferred from a similar title, is a merge nobody can review.

**Guard the match with a field that should not change.** If the candidate and the record disagree on something stable, such as the category, refuse the update and send it back instead of merging. A refused update costs one retry. A wrong merge corrupts a record that already held correct data.

**Choose a merge rule for each field.** A field that describes the current state, such as the explanation, a score, or a pointer to code at the latest commit, is replaced. A field that records history, such as source references or the inputs a record came from, is unioned in order, old first. A field that is evidence, such as a past mistake, is kept unless the update brings a new one.

**Mark an input done only after its writes succeed.** If the done mark is written first, a crash mid-run loses the input's records and the retry skips it. If it is written last, a retry repeats the work, and the rules above make that repeat harmless.

## In this repo

A concept note is the stored entity, and its slug is the key. A session is the input, and its id is the input key. The repo-wide convention: the model never edits a note file. It stages a candidate with or without `updates: <slug>`, and code does the match check, the guard and the merge.

### Map

| Step | Code |
|---|---|
| Skip a seen input | `course done` drains a session from the queue once its writes succeed (`6c3f50b:skills/learning-curve/SKILL.md:L129`) |
| Match | `updates`, an optional `Slug`: a slug the model copies from the list of existing notes (`6c3f50b:learning_curve/models.py:L184`) |
| Create or check the match | a new slug must be free; an `updates` slug must name a file (`6c3f50b:learning_curve/concept.py:L94-100`) |
| Guard | refuse an update that changes `category` or `part` (`6c3f50b:learning_curve/concept.py:L102-108`) |
| Merge | replace code refs into re-cited files, union `session_ids` and `sources`, keep `misconception` (`7cf1113:learning_curve/concept.py:L109-124`) |

### Traced flow: a concept recurs in a new session

1. **Match.** The extractor sees the existing note slugs and sets `updates: <slug>` on the candidate. `Slug` allows only the shape `slugify` outputs, so the slug is safe to use as a path (see [Untrusted names as paths](../safe-file-writes/untrusted-names-as-paths.md)).
2. **Check.** `plan_concept` reads `docs/concepts/<slug>.md`. A slug with no note raises `FileNotFoundError` (`6c3f50b:learning_curve/concept.py:L99-100`).
3. **Guard.** If the candidate's category or part differs from the note's, the update is refused with `reuse <old>` in the message (`6c3f50b:learning_curve/concept.py:L106-108`). Decision: **refuse an update that changes a note's category** ([ADR 0061](../../decisions/0061-refuse-an-update-that-changes-a-note-s-category.md)). Keeping the old category silently would keep the note tidy, but a mismatch such as `updates: regex-dispatch-table` with category "Error handling" usually means the wrong note was matched.
4. **Merge.** An old code ref is dropped when the update cites the same file again, because a code ref points at one commit, and a stale one would keep `code drift` flagging the note. Old refs into files the update does not cite stay, since they are still the note's only evidence for those files. A drift update is different: it re-cites all the code the note still needs, so it sets `replace_code` and every old code ref goes (`7cf1113:learning_curve/concept.py:L109-115`). Decision: **drift updates replace code refs, harvest updates keep refs into other files** ([ADR 0106](../../decisions/0106-drift-updates-replace-code-refs-harvest-updates-keep-other-files.md)). One fixed rule failed one caller or the other: replace-all lost a harvest note's only ref into a file its session did not touch, and the narrow rule left a renamed file's old ref for drift to report forever. `session_ids` and `sources` are unioned, old first. A misconception the update omits is kept, since a past mistake remains evidence of a gap (`7cf1113:learning_curve/concept.py:L118-119`). The rubric and explanation come from the new candidate.
5. **Mark done.** Only when the session's writes succeed does the skill run `course done <session_id>`. A failed write leaves the session queued (`6c3f50b:skills/learning-curve/SKILL.md:L128-129`).

Matching only works against notes that exist. When every queued session was extracted up front, session B never saw the note session A was about to write and proposed a duplicate instead of an update. Decision: **finish one session before extracting the next** ([ADR 0056](../../decisions/0056-finish-one-session-before-extracting-the-next.md)), re-listing slugs each time. The tradeoff accepted: one review per session instead of one per batch.

Notes: [Two kinds of duplicate note, two different guards](../../concepts/two-kinds-of-duplicate-note-two-different-guards.md), [An update replaces a note's code refs but keeps its history](../../concepts/an-update-replaces-a-note-s-code-refs-but-keeps-its-history.md), [A category mismatch on update can mean the wrong note](../../concepts/a-category-mismatch-on-update-can-mean-the-wrong-note.md)

## Footnotes

- Without `replace_code`, files are matched by exact path. A harvest update citing `c.py` after a rename from `a.py` keeps the old `a.py` ref; the next drift review, which sets the flag, clears it.
- The PostgreSQL page cited is the current version's (19).

## Sources

- [Stripe API § Idempotent requests](https://docs.stripe.com/api/idempotent_requests#api-section-idempotent_requests), accessed 2026-12-29
- [Record linkage § Data preprocessing](https://en.wikipedia.org/wiki/Record_linkage#Data_preprocessing), accessed 2026-12-29
- [Record linkage § Deterministic record linkage](https://en.wikipedia.org/wiki/Record_linkage#Deterministic_record_linkage), accessed 2026-12-29
- [Record linkage § Probabilistic record linkage](https://en.wikipedia.org/wiki/Record_linkage#Probabilistic_record_linkage), accessed 2026-12-29
- [PostgreSQL INSERT § ON CONFLICT Clause](https://www.postgresql.org/docs/current/sql-insert.html#SQL-ON-CONFLICT), accessed 2026-12-29
