# Note granularity

## The concept

A pipeline that asks a model to "extract the lessons" gets back whatever size of unit the model picks. Sometimes that is one sprawling note covering four ideas, sometimes twenty one-line facts. Everything downstream depends on that unit: counts, thresholds, merging, deleting, quizzing. A pipeline that leaves the unit to the model cannot rely on any of them.

### What granularity is

**Granularity** is the size of one stored record: how much one note, ticket or finding is allowed to hold. A pipeline that stores model output as notes has to fix three things before the first run:

1. **The unit.** One record holds one idea, complete enough to stand on its own.
2. **The bar.** The test an idea must pass to become a record at all.
3. **The classification.** Where each record sits, so it can be counted and selected.

Then the records are used: counted per group, filtered, merged with new ones, read back by a later run. Anthropic describes notes kept outside the context window as an agent's memory: they "get pulled back into the context window at later times" ([Effective context engineering § Structured note-taking](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#structured-note-taking)). A note that a later run reads back with no surrounding conversation has to make sense on its own.

Classification is a choice between two structures. A single hierarchy has "one correct way to classify each item". Non-hierarchical sets allow "multiple ways to classify an item" ([Tag (metadata) § Overview](https://en.wikipedia.org/wiki/Tag_(metadata)#Overview)). A pipeline usually needs both: a category that partitions the records, and tags that cross-link them.

As an example, take four notes. Two of them touch both validation and regular expressions, and they are counted first with several categories per note, then with one:

```
several categories: {'Validation': 3, 'Regex': 2, 'Files': 1} total 6 for 4 notes
one category:       {'Validation': 2, 'Files': 1, 'Regex': 1} total 4
drop 'Regex' keeps: ['Reject unknown keys', 'Exclusive-create mode']
```

With several categories, the per-category counts add up to 6 for 4 notes. A "3 notes in Validation" threshold fires on notes that are also counted under Regex. Dropping the topic "Regex" silently removes a note the user had filed under Validation. With one category per note, the counts add up to the total, and a drop removes exactly the notes in it.

**What sorting by importance does not do.** A pipeline that writes every fact it finds and ranks them afterwards still has to store, review and merge all of them. If most of the notes are trivia, the ranking puts trivia in order. It cannot turn trivia into lessons. The bar belongs at extraction.

### Rules

**One idea per record.** A note about two ideas cannot be updated when one of them changes, cannot be matched cleanly against a new note about either, and makes one quiz question ask two things. If an idea seems to need two categories, it is usually two ideas, and it should be two notes.

**Set the bar at extraction.** Write a test the model applies before it writes a note, such as "would a senior engineer bring this up when walking a new teammate through the code?" Mechanics that fail the test can still appear as one line under the idea they serve, but they are not records of their own.

**One category per record; cross-links go in tags.** Counts, drops and course sections all need a partition. Tags carry the other connections ("regex", "concurrency") and are never counted.

**Count only what passed the bar.** A threshold such as "quiz when a category holds five notes" fires early if trivia fills the count. Count records at or above an importance level, so the number measures material rather than how much the model wrote.

**Size by content, not by input.** One long debugging session may teach three ideas, and a short design discussion fifteen. A quota per session forces padding in one case and cuts in the other.

## In this repo

A concept note is the repo's unit: one `Concept` per file in `docs/concepts/`. It is capped at 600 characters of explanation, has exactly one `category`, and can carry any number of `tags`. The repo-wide convention is that chapters teach high-level concepts, and mechanics become footnotes under the concept they serve.

### Map

| Granularity choice | Code |
|---|---|
| Unit: one concept, explanation at most 600 chars | `6c3f50b:learning_curve/models.py:L173-175` |
| Classification: one category, free tags | `6c3f50b:learning_curve/models.py:L177`, `6c3f50b:learning_curve/models.py:L183` |
| Bar: high-level concepts; mechanics as footnotes | `6c3f50b:skills/code-lessons/SKILL.md:L10` |

### Traced flow: from too many notes to a bar

1. **Unit, first try.** The first code-lessons eval wrote one note per concept the code used. The review kept 6 of 11. The 5 it dropped were mechanics, "true but not how the code works" (`6c3f50b:docs/decisions/0094-teach-high-level-concepts-as-the-course-core-with-mechanics.md:L13`).
2. **Bar.** Decision: **high-level concepts in chapters; mechanics are footnotes** ([ADR 0094](../../decisions/0094-teach-high-level-concepts-as-the-course-core-with-mechanics.md), superseded by ADR 0095, which still makes fine mechanics footnotes, `6c3f50b:DESIGN.md:L14`). The tradeoff accepted: "a mechanic is learned only when it bites".
3. **Classification.** Decision: **one category plus tags** ([ADR 0062](../../decisions/0062-one-category-per-note-cross-cutting-labels-go-in-tags.md)). The option weighed was several categories per note. It was rejected because counts, drops and course sections each need a partition: "A note that seems to hold two concepts should be two notes."
4. **Count.** Decision: **quiz readiness is a code threshold over important notes** ([ADR 0073](../../decisions/0073-quiz-readiness-is-a-code-threshold-announced-at-sessionstart.md)). A category is ready when it holds N unquizzed notes at or above an importance threshold, counted in code (`6c3f50b:DESIGN.md:L139`). N is still open.

Notes: [Too many fine-grained notes force the rubric to rank minutiae](../../concepts/too-many-fine-grained-notes-force-the-rubric-to-rank-minutia.md), [A category is a partition; tags carry cross-links](../../concepts/a-category-is-a-partition-tags-carry-cross-links.md), [Chapters are a derived join through `session_ids`, not a field on the note](../../concepts/chapters-are-a-derived-join-through-session-ids-not-a-field.md)

## Footnotes

- The 600-character cap is a size limit Pydantic enforces (`max_length=600`): it cannot tell one idea from two, but a note that sprawls past it fails validation and goes back to the model.

## Sources

- [Effective context engineering for AI agents § Structured note-taking](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#structured-note-taking), accessed 2026-12-29
- [Tag (metadata) § Overview](https://en.wikipedia.org/wiki/Tag_(metadata)#Overview), accessed 2026-12-29
