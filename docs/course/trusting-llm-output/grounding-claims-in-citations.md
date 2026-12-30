# Grounding claims in citations

## The concept

A model writes fluent claims whether or not its input supports them, and a reader cannot tell the supported ones from the rest by how they read. A schema can force a reply to have the right fields; it cannot tell whether what the fields say is true.

### What grounding is

Grounding ties each claim to the evidence it came from, as a pointer that a program or a person can follow and check. It has five stages:

1. **Address the evidence.** Split the input the model reads into units, each with a label it can cite: a line marker, a document index, a sentence. Claude's citations feature does this for you: it splits a plain-text document into sentences, and each citation in the reply names a character range in that document ([Citations § How citations work](https://platform.claude.com/docs/en/build-with-claude/citations#how-citations-work)).
2. **Claim with a pointer.** The model writes each claim together with the labels of the units that support it.
3. **Check existence.** Code checks that every pointer lands on a real unit of that input. This is exact and cheap.
4. **Check support.** Someone checks that the unit says what the claim says. This needs judgment: a reviewer, or a second model pass that must find a supporting quote for each claim ([Reduce hallucinations § Basic hallucination minimization strategies](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations#basic-hallucination-minimization-strategies)).
5. **Retract.** A claim that fails either check is removed, not kept with a warning. The same docs: if Claude "can't find a quote, it must retract the claim".

A three-line policy, labelled by line, and three claims a model returned with their citations (the claims are illustrative; no API was called). The checker does stage 3:

```
doc = {1: "Refunds are issued within 14 days of a return.",
       2: "Items bought on sale can be exchanged but not refunded.",
       3: "Returns need the original receipt."}
claims = [
    {"claim": "Sale items cannot be refunded.", "cites": [2]},
    {"claim": "Refunds take up to 30 days.", "cites": [5]},
    {"claim": "Returns need no receipt.", "cites": [3]},
]
for c in claims:
    missing = [n for n in c["cites"] if n not in doc]
    ...
```

```
ok   Sale items cannot be refunded. -> ['Items bought on sale can be exchanged but not refunded.']
FAIL Refunds take up to 30 days. cites no such line: [5]
ok   Returns need no receipt. -> ['Returns need the original receipt.']
```

The second claim cites a line that does not exist, and code catches it. The third passes the check and is false: line 3 says the opposite. Only stage 4 catches it, by reading the line the checker printed next to the claim.

**What a foreign key does not do.** A foreign-key constraint is the database's existence check: it proves the referenced row is there, not that it is the row the writer meant. A citation check works the same way. Support has no constraint to declare; it is read.

### Rules

**Cite labels the input carries, never positions the model counts.** A model asked for "the line number" of a sentence in a long passage counts, and can miscount; a label written into the input, such as `L64` in front of a message, is copied instead. `[5]` above is a label nobody gave. Give every citable unit its label in the text the model reads, and accept only those labels.

**A format check is not an existence check.** `5` is a well-formed line number, and `L5` would match the pattern `L<n>`. Only a lookup against the evidence itself, as `n not in doc` does above, tells a real pointer from a plausible one.

**Existence is not support.** The third claim cites a real line that contradicts it. Code can prove a pointer resolves; whether the text there backs the claim needs a reader. Make that reading cheap: show the cited text beside the claim, as the checker does, or ask the model to quote before it claims. For long documents the docs suggest extracting "word-for-word quotes first" and working from them ([Reduce hallucinations § Basic hallucination minimization strategies](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations#basic-hallucination-minimization-strategies)).

**Give the model a way out.** Telling Claude it may admit uncertainty "can drastically reduce false information" (same section). A model that must cite something for every slot will cite something; one allowed to say "no supporting line" can leave the claim out.

## In this repo

Every record a skill stages must cite its evidence, and code checks each citation's existence before the record is written; support is left to the user. The one convention: evidence is a `Source` with a `kind` and a `ref`, and each kind has its own format and its own check (`6c3f50b:DESIGN.md:L84-90`).

### Map

| Piece | Code | Job |
|---|---|---|
| Required evidence | `Concept.sources` (`6c3f50b:learning_curve/models.py:L181`), `Decision.source` (`6c3f50b:learning_curve/models.py:L120`) | A note needs at least one source; a decision has one. |
| Format per kind | `_REF_PATTERNS` (`6c3f50b:learning_curve/models.py:L22-32`), `check_ref_matches_kind` (`6c3f50b:learning_curve/models.py:L55-64`) | Transcript, code, PR, commit, inferred and doc refs each have a pattern. |
| Transcript existence | `check_ref_is_entry_marker` (`6c3f50b:learning_curve/models.py:L66-81`) | Both ends land on a message in that session's digest. |
| Code existence | `check_code_ref_exists` (`6c3f50b:learning_curve/models.py:L83-99`) | The file exists at the commit and the lines are inside it; see [Citing code at a commit](citing-code-at-a-commit.md). |
| Right session | `check_refs_cite_own_sessions` (`6c3f50b:learning_curve/models.py:L195-205`) | A note cites only sessions it lists. |

### Traced flow: a transcript citation from digest to review

1. **Address the evidence.** The model reads a digest of the session, not a summary, and each entry starts with the raw transcript line it came from, such as `L64 assistant: ` (`6c3f50b:skills/learning-curve/SKILL.md:L43`). The skill forbids reading the raw transcript, because only the digest's markers are valid citations (`6c3f50b:skills/learning-curve/SKILL.md:L35`). Decision: **extract from the digest** ([ADR 0024](../../decisions/0024-extract-from-the-transcript-digest-not-a-summary.md)). A summary is shorter, but it drops rejected alternatives and pushback and cannot carry line citations.

2. **Claim with a pointer.** The model writes a source such as `{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L91-320"}`, with both ends on entry markers; the skill says never to cite a line counted inside an entry (`6c3f50b:skills/learning-curve/SKILL.md:L43`).

3. **Check format, then existence.** The format check runs first (`6c3f50b:learning_curve/models.py:L58-63`), then the marker check reads the digest's markers from the validation context (`6c3f50b:learning_curve/models.py:L73-80`):

   ```
   markers = (info.context or {}).get("markers")
   if markers is None or self.kind != "transcript":
       return self
   session, lines = self.ref.split(":L")  # safe: check_ref_matches_kind already ran
   valid = markers.get(session, set())
   for n in lines.split("-"):
       if int(n) not in valid:
           raise ValueError(f"ref {self.ref!r}: L{n} is not an entry in the digest")
   ```

   Why both checks: the first extraction spike "cited 18 well-formed refs that pointed at nothing" (`6c3f50b:DESIGN.md:L203`). Decision: **check through the validation context** ([ADR 0040](../../decisions/0040-check-citations-against-the-digest-through-pydantic-validati.md)), so a bad citation takes the same error-to-retry path as every other error; see [Validation context](../data-validation-with-pydantic/validation-context.md). The check skips when no context is passed, so the CLI fails closed instead: `validate` rejects a transcript ref given without `--session` (`6c3f50b:learning_curve/validate.py:L26-28`, [ADR 0058](../../decisions/0058-validate-and-adr-reject-a-transcript-ref-without-session.md)).

4. **Check support.** Left to people. In review the user confirms, edits or rejects each candidate, and sees its citations on request (`6c3f50b:skills/learning-curve/SKILL.md:L108-110`). Code proves the line exists; the reviewer judges that it says what the note claims.

5. **Retract.** A candidate that cannot pass without inventing a citation is dropped and the user is told why (`6c3f50b:skills/learning-curve/SKILL.md:L104`).

Notes: [A citation can be well-formed and still point at nothing](../../concepts/a-citation-can-be-well-formed-and-still-point-at-nothing.md), [Find candidates loosely so the strict validator can reject them](../../concepts/find-candidates-loosely-so-the-strict-validator-can-reject-t.md), [A source kind records provenance a format check cannot](../../concepts/a-source-kind-records-provenance-a-format-check-cannot.md)

## Footnotes

- `L12` cites one line, not line 12 to the end ([ADR 0010](../../decisions/0010-l12-cites-one-line-not-line-12-to-the-end.md)), so a ref keeps its meaning as a transcript grows.
- `commit` and `inferred` share one SHA pattern (`6c3f50b:learning_curve/models.py:L29-30`); the kind records who stands behind a decision, which no format check can tell ([ADR 0057](../../decisions/0057-add-a-commit-source-kind-instead-of-citing-commits-as-inferr.md)).
- A doc ref needs `accessed` because pages change after they are cited ([ADR 0096](../../decisions/0096-cite-web-sources-by-url-and-section-with-an-access-date.md)); its `#fragment` must come from the page's HTML ids, since a guessed one passes the format check (`6c3f50b:skills/code-lessons/SKILL.md:L74`).

## Sources

- [Citations § How citations work](https://platform.claude.com/docs/en/build-with-claude/citations#how-citations-work), accessed 2026-12-27
- [Reduce hallucinations § Basic hallucination minimization strategies](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations#basic-hallucination-minimization-strategies), accessed 2026-12-27
