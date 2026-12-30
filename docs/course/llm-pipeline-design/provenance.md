# Provenance

## The concept

A store filled by a model pipeline mixes several kinds of record. Some state what a person said. Some are the model's reading of a log. Some restate a web page that has changed since. Months later they all look the same: a title, some text, a date. A reader who wants to rely on one, or a tool that wants to re-check it, needs to know where each one came from and who stands behind it.

### What provenance is

**Provenance** is the record of where a thing came from. The W3C's PROV model defines it as describing "the entities and activities involved in producing and delivering or otherwise influencing a given object". It serves purposes such as "making judgements about information to determine whether to trust it" ([PROV Primer § Introduction](https://www.w3.org/TR/prov-primer/#introduction)). PROV names three parts that map directly onto a pipeline's records:

- **Derivation.** One entity "was derived from" another when its content is "at least partly due to" it, as a chart is derived from its data ([§ Derivation and Revision](https://www.w3.org/TR/prov-primer/#derivation-and-revision)). For a note, this is the source it cites.
- **Attribution.** An entity is "attributed to an agent to express the agent's responsibility for that entity". An agent can be "a person, a piece of software", or an organization ([§ Agents and Responsibility](https://www.w3.org/TR/prov-primer/#agents-and-responsibility)). For a note, this is who stated it: the user, or the model inferring.
- **Versions.** A web page edited over time is one entity, and "each version of the webpage is also an entity" ([§ Alternate Entities and Specialization](https://www.w3.org/TR/prov-primer/#alternate-entities-and-specialization)). For a citation, it matters which version was read.

A pipeline records provenance in four steps:

1. **Cite** the source each record was derived from, as a pointer a reader can open.
2. **Pin** the version: a commit for code, an append-only copy for a log, an access date for a web page.
3. **Attribute** the record: a `kind` field that says whether a person stated it or a model inferred it.
4. **Use it**: filter, badge or re-check records by their provenance, without rereading them.

As an example, three decision records cite two commits and a web page. Two of them have refs of the same shape:

```
ref shape alone: [True, True]
needs confirming: ['Cap entries at 8k']
may have changed since read: [('Pin code refs', '2026-12-29')]
```

A SHA pattern accepts both commit refs, so the format cannot tell "the user named this commit as the decision" from "the model guessed this commit is where it happened". The `kind` field can. Code then lists the inferred record for a person to confirm, and the doc record for a re-read, because pages change after they are cited.

**What a `source` URL alone does not do.** A link says where to look, but not who chose it, which version was read, or whether the record repeats the source or interprets it. Those are the fields that decide whether to trust the record.

### Rules

**Record who stands behind each record, not only what it cites.** A person's stated decision and a model's inference can cite the same commit. Give them different kinds, so later code can badge an inferred record, ask for confirmation, or weight it lower.

**Pin the version you read.** A pointer to something that changes points somewhere else later. Cite code at a commit (see [Citing code at a commit](../trusting-llm-output/citing-code-at-a-commit.md)), cite a log only once it has stopped growing, and store the date you read a web page.

**Take the rationale only from the source that holds it.** If the evidence does not state why, leave the reason out rather than let the model supply one that sounds right. An invented reason with a real citation looks better sourced than it is.

**Keep provenance when a record is revised.** A revision is a new version of the same entity. Add the new sources after the old ones instead of replacing them, so the record still shows every input it came from (see [Updates and duplicates](updates-and-duplicates.md)).

**Make provenance a field, not a sentence.** "Inferred from history" inside the text can't be filtered. A `kind` with a fixed set of values can be validated, counted and queried.

## In this repo

Every ADR and note carries typed sources. Each `Source` has a `kind` from a closed set and a `ref` whose shape depends on the kind. A `doc` source also has an `accessed` date. The repo-wide convention: provenance is checked by the same validator that checks the record, not left to the writer.

### Map

| Provenance part | Code |
|---|---|
| Kinds: `transcript`, `code`, `pr`, `commit`, `inferred`, `doc` | `6c3f50b:learning_curve/models.py:L50` |
| Ref shape per kind; `commit` and `inferred` share one pattern | `6c3f50b:learning_curve/models.py:L24-32` |
| `accessed` for a page read on a date | `6c3f50b:learning_curve/models.py:L52-53` |
| Rationale only from the user | `6c3f50b:skills/decision/SKILL.md:L36` |

### Traced flow: a decision the user states

1. **Attribute.** The user names commit `4b86f14` as where a decision landed. Decision: **add a `commit` kind instead of citing commits as `inferred`** ([ADR 0057](../../decisions/0057-add-a-commit-source-kind-instead-of-citing-commits-as-inferr.md)). The options were dropping commit citations and reusing `inferred` for any SHA. The tradeoff accepted: a schema change, so that "a decision the user stated is not labelled a guess".
2. **Pin.** The `decision` skill cites a PR or commit and never the live session (`6c3f50b:skills/decision/SKILL.md:L23`). Decision: **end the session first** ([ADR 0059](../../decisions/0059-the-decision-skill-cites-only-a-pr-or-commit-never-the-live.md)). A live transcript is still growing, so "line refs into it have nothing fixed to point at". A code ref is pinned the same way, as `<sha>:<path>:L<n>` ([ADR 0090](../../decisions/0090-pin-a-code-ref-to-a-commit.md)).
3. **Cite.** `Source` checks the ref against its kind's pattern with `fullmatch` (`6c3f50b:learning_curve/models.py:L58`), and code and transcript refs against the lines they name (see [Grounding claims in citations](../trusting-llm-output/grounding-claims-in-citations.md)).
4. **Rationale.** The skill fills `context`, `options_considered` and `tradeoffs` only from what the user says (`6c3f50b:skills/decision/SKILL.md:L36`), and a suggestion is used only after the user accepts it.

Notes: [A source kind records provenance a format check cannot](../../concepts/a-source-kind-records-provenance-a-format-check-cannot.md), [A recorded decision takes its rationale only from the person who made it](../../concepts/a-recorded-decision-takes-its-rationale-only-from-the-person.md), [WebFetch drops heading ids, so take a cited fragment from the HTML](../../concepts/webfetch-drops-heading-ids-so-take-a-cited-fragment-from-the.md)

## Footnotes

- `accessed` is left out of a dump when unset (`exclude_if`), so records without it keep their old shape (`6c3f50b:learning_curve/models.py:L53`).

## Sources

- [PROV Model Primer § Introduction](https://www.w3.org/TR/prov-primer/#introduction), accessed 2026-12-29
- [PROV Model Primer § Agents and Responsibility](https://www.w3.org/TR/prov-primer/#agents-and-responsibility), accessed 2026-12-29
- [PROV Model Primer § Derivation and Revision](https://www.w3.org/TR/prov-primer/#derivation-and-revision), accessed 2026-12-29
- [PROV Model Primer § Alternate Entities and Specialization](https://www.w3.org/TR/prov-primer/#alternate-entities-and-specialization), accessed 2026-12-29
