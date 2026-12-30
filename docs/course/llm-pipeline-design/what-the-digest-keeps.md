# What the digest keeps

## The concept

Raw source data is mostly noise to a model. An agent's log holds tool calls, tool output, file snapshots and status records, while the reasoning a reader wants is a small fraction of it. Feed the whole log and the model spends its context on bookkeeping. Feed a careless summary and it loses the evidence and any way to point back at it.

### What a model-facing view is

A **view** is text that code builds from a source for one model task. It keeps what the task needs, drops the rest, and labels each kept piece with where it came from. Anthropic's guide states the goal as "the smallest possible set of high-signal tokens" ([Effective context engineering § The anatomy of effective context](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#the-anatomy-of-effective-context)). It also names one large, safe cut: once a tool result has been used, "why would the agent need to see the raw result again?" ([§ Compaction](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#compaction)).

Code builds a view in four steps:

1. **Choose the source** that actually holds the evidence for the task.
2. **Filter** each record by its type: keep the kinds that carry the signal, drop the rest.
3. **Label** each kept record with its position in the source, so a claim can cite it.
4. **Clip** any record that is still too long (see [Context budgets](context-budgets.md)).

A view is thrown away after use: the source stays on disk and remains the record. Anthropic's long-context advice points the same way. Put each document's source in its own tag, and have the model quote the parts it relies on before it answers ([Prompting best practices § Long context prompting](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/long-context-tips#long-context-prompting)).

For example, a seven-line agent log holds a question, a tool call, a tool result, an answer, a file snapshot, a line cut off mid-write, and a reply. The view keeps text from `user` and `assistant` and numbers each entry by its line in the file:

```
L1 user: Should the cache live in Redis or in process?
L4 assistant: In process: one server, no new service. Revisit at a second server.
L7 user: Agreed. Ship it.
```

466 bytes became 163. The decision and its reason are intact, and `sed -n 4p log.jsonl` opens the exact line behind `L4`.

The same view numbered by entry instead of by source line:

```
L1 user: Should the cache live in Redis or in process?
L2 assistant: In process: one server, no new service. Revisit at a second server.
L3 user: Agreed. Ship it.
```

This looks tidier, but a citation of `L2` now opens the tool call in the file, not the answer. Every pointer the model writes is wrong, and nothing reports it.

**What a summary does not do.** Asking a model to summarize the log first is shorter still. But a summary is new model text: it drops the alternatives it found unimportant, it may state a reason nobody gave, and it has no lines in the source to cite. A view only removes text and never rewrites it.

### Rules

**Keep positions from the source, not from the view.** Count every raw line, including blank, malformed and filtered ones, before skipping anything. A gap in the numbers (`L1`, `L4`) is the only trace of a dropped line, and the view needs nothing more.

**Filter by record type, and know which types are not what they seem.** A log format may store a machine-written record under a human type. For example, an agent's automatic summary may be saved as a `user` message. Filter on the flag that marks it, and test against a fresh real log, since a fixture copied once keeps passing after the format changes.

**Skip bad input to a throwaway view; fail loudly on what you store.** A torn last line in a log costs one entry in the view, and later positions stay valid, so skip it and go on. A record that will be written to disk, such as a note or a decision, stays wrong forever, so reject it. Still crash on input that means the format itself changed, such as a missing key or a file that is not UTF-8.

**Choose the source that holds the evidence.** Code shows what was built. A commit body often says why. A conversation shows the alternatives and the mistakes. A view built from the wrong source pushes the model to invent what the source never held. If a reason is missing from the source, leave it out of the record.

**Drop tool output once it has been used.** A tool result is evidence for the step that called it. The conversation around it records what the result showed and what was decided, and that is what a later reader needs.

## In this repo

The repo builds two views: a session's digest from a Claude Code transcript, and code with history from git. Both label every line so it can be cited, and both are printed fresh for each run and never stored. The repo-wide convention: the model works only from a view, never from the raw source (`6c3f50b:skills/learning-curve/SKILL.md:L35`).

### Map

| View step | Code |
|---|---|
| Label: raw line numbers | `enumerate(f, start=1)` before any skip (`6c3f50b:learning_curve/transcript.py:L46-47`) |
| Skip a torn line | `except json.JSONDecodeError: continue` (`6c3f50b:learning_curve/transcript.py:L50-55`) |
| Filter by type and flag | only `user`/`assistant`, not `isMeta` or `isCompactSummary` (`6c3f50b:learning_curve/transcript.py:L56-61`) |
| Drop tool calls, tool results and thinking | `_text` keeps only `text` blocks (`6c3f50b:learning_curve/transcript.py:L20-24`) |
| Drop harness wrappers | `_NOISE_PREFIXES`, matched exactly (`6c3f50b:learning_curve/transcript.py:L13`) |
| Valid citations | `markers` returns the entry line numbers, the only `L<n>` a ref may use (`6c3f50b:learning_curve/transcript.py:L68-70`) |
| Reasons from history | `history` prints each commit's subject and body (`%b`) (`6c3f50b:learning_curve/code.py:L128-135`) |

### Traced flow: one transcript into a digest

1. **Choose the source.** Decision: **extract from a digest, not a summary** ([ADR 0024](../../decisions/0024-extract-from-the-transcript-digest-not-a-summary.md)). A summary is model text with no lines to cite.
2. **Label.** `digest` numbers every line of the JSONL file as it reads it. In a test with line 2 malformed, the digest shows `L1`, then `L3` (`6c3f50b:tests/test_transcript.py:L23-33`).
3. **Skip.** Decision: **skip only malformed JSONL lines; crash on everything else** ([ADR 0027](../../decisions/0027-skip-only-malformed-jsonl-lines-in-the-digest-crash-on-other.md)). `SessionEnd` copies a transcript that may still be flushing, so its last line can be cut mid-JSON. A non-object line or a missing key still raises.
4. **Filter.** After a context overflow, Claude Code saves its summary ("This session is being continued...") as a `type: user` entry. Decision: **drop compaction summaries, detected by the `isCompactSummary` flag** ([ADR 0026](../../decisions/0026-drop-compaction-summaries-from-the-digest.md), [ADR 0028](../../decisions/0028-detect-compaction-summaries-by-the-iscompactsummary-flag-not.md)). The flag is undocumented, so the README says to re-check a fresh transcript after Claude Code upgrades (`6c3f50b:README.md:L61`).
5. **Keep text only.** Assistant entries keep only their `text` blocks; `thinking` and `tool_use` are dropped (`6c3f50b:learning_curve/transcript.py:L24`). Of 901 lines in one session, 157 were `assistant` and 109 `user`; the rest were bookkeeping, and the session shrank from 1.6 MB to about 11 KB (commit `300e21b`).

The code path chooses its source the same way. `history` keeps commit bodies because subjects alone would drop the reasons. Commit `a5285dc` explains a pathspec bug that no line of code describes (`6c3f50b:learning_curve/code.py:L129`).

Notes: [The digest keeps conversation, not bookkeeping](../../concepts/the-digest-keeps-conversation-not-bookkeeping.md), [A digest entry is one JSONL line with text](../../concepts/a-digest-entry-is-one-jsonl-line-with-text.md), [Digest entries keep the transcript's own line numbers](../../concepts/digest-entries-keep-the-transcript-s-own-line-numbers.md), [A compaction summary is model text in a user entry](../../concepts/a-compaction-summary-is-model-text-in-a-user-entry.md), [A truncation marker should say how much was cut](../../concepts/a-truncation-marker-should-say-how-much-was-cut.md)

## Footnotes

- An entry is one JSONL line that still has text after filtering, not a request and its reply. One prompt can produce dozens of raw lines and a single text answer.
- Harness wrappers are matched by exact prefix, not by any leading `<`, so a real message that starts with a tag (a pasted `<Button>`) is kept; a new wrapper type leaks through until added ([ADR 0025](../../decisions/0025-drop-harness-wrappers-by-exact-prefix.md)).

## Sources

- [Effective context engineering for AI agents § The anatomy of effective context](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#the-anatomy-of-effective-context), accessed 2026-12-29
- [Effective context engineering for AI agents § Compaction](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#compaction), accessed 2026-12-29
- [Prompting best practices § Long context prompting](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/long-context-tips#long-context-prompting), accessed 2026-12-29
