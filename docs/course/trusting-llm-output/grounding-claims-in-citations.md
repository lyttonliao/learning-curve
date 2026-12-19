# Grounding claims in citations

## The concept

A model states fluent claims whether or not its input supports them. Grounding ties each claim to evidence a reader, or a program, can check. Anthropic's guidance on reducing hallucinations gives the moves ([Reduce hallucinations § Basic hallucination minimization strategies](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations#basic-hallucination-minimization-strategies)):

- **Allow "I don't know".** Explicit permission to admit uncertainty "can drastically reduce false information".
- **Quote first.** For long documents, extract word-for-word quotes before doing the task, so the answer works from the text.
- **Verify with citations.** Have the model cite a quote or source for each claim, then check each claim against a supporting quote; if none is found, the claim is retracted.

The Claude API's citations feature builds this in: documents are chunked (sentences, by default), and each claim in the response carries citations to specific locations, such as a character range in a plain-text document ([Citations § How citations work](https://platform.claude.com/docs/en/build-with-claude/citations#how-citations-work)).

A citation can be checked at two depths. **Existence**: the cited location is real. **Support**: the text there says what the claim says. Code can check existence cheaply and exactly. Support needs judgment: a human, or a second model pass.

Example: a note claims "the hook fails open" and cites a transcript line. Existence: that line is a real message in the session. Support: the message is where the developer chose to fail open, not a line that merely mentions hooks.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Ref format per kind | `_REF_PATTERNS` (`de2a08d:learning_curve/models.py:L22-32`) | Transcript, code, PR, commit, inferred and doc refs each have a pattern. |
| Transcript refs | `Source.check_ref_is_entry_marker` (`de2a08d:learning_curve/models.py:L66-81`) | Both ends land on a message in that session's digest. |
| Code refs | `Source.check_code_ref_exists` (`de2a08d:learning_curve/models.py:L83-99`) | The file exists at the commit and the lines are inside it. |
| Doc refs | `de2a08d:learning_curve/models.py:L31`, `Source.check_accessed_only_for_doc` (`de2a08d:learning_curve/models.py:L101-106`) | A URL with a `#section`, and the date it was read. |
| Own sessions | `Concept.check_refs_cite_own_sessions` (`de2a08d:learning_curve/models.py:L197-207`) | A note cites only sessions it lists. |

Every record needs at least one source: `sources` has `min_length=1` (`de2a08d:learning_curve/models.py:L181`), and a `Decision` has one `source` (`de2a08d:learning_curve/models.py:L120`).

### Traced flow: checking a transcript citation

1. The model reads a digest, not a summary. Each message is keyed by its raw transcript line, so the model can cite what it read. Decision: **extract from the digest** ([ADR 0024](../../decisions/0024-extract-from-the-transcript-digest-not-a-summary.md)). A summary is shorter, but it drops rejected alternatives and pushback and cannot carry `L<n>` citations.

2. The model writes a source such as `{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L91-320"}`. The format check runs first (`de2a08d:learning_curve/models.py:L58-63`).

3. The existence check reads the digest's entry markers from the validation context (`de2a08d:learning_curve/models.py:L73-80`):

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

   A ref into the middle of a message, or past the end, fails. Decision: **check through the validation context** ([ADR 0040](../../decisions/0040-check-citations-against-the-digest-through-pydantic-validati.md)). A separate check in the CLI would keep the model pure; the context sends a bad citation down the same error-to-retry path as every other error. The cost: the check is skipped when no context is passed.

4. Support is left to people. In the review step the user confirms, edits or rejects each candidate, and sees its citations on request (`de2a08d:skills/learning-curve/SKILL.md:L108-110`). Code proves the line exists; the reviewer judges that it says what the note claims.

## Footnotes

- `L12` cites one line, not line 12 to the end ([ADR 0010](../../decisions/0010-l12-cites-one-line-not-line-12-to-the-end.md)), so a ref keeps its meaning as a transcript grows.
- A doc ref needs `accessed` because pages change after they are cited ([ADR 0096](../../decisions/0096-cite-web-sources-by-url-and-section-with-an-access-date.md)); the `#fragment` must come from the page's HTML ids, since a guessed one passes the format check (`de2a08d:skills/code-lessons/SKILL.md:L45`).

## Sources

- [Reduce hallucinations § Basic hallucination minimization strategies](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations#basic-hallucination-minimization-strategies), accessed 2026-12-18
- [Citations § How citations work](https://platform.claude.com/docs/en/build-with-claude/citations#how-citations-work), accessed 2026-12-18
