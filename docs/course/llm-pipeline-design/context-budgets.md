# Context budgets

## The concept

A model reads one request at a time, and a request has a size limit. A pipeline that feeds it raw logs, whole repositories or many documents at once will hit that limit. Before the limit, quality drops: the model gets worse at finding what matters in a long input. Every input a pipeline builds has to be sized for that one read.

### What a context budget is

The **context window** is all the text a model can refer to in one request, including the reply it writes. Anthropic calls it the model's "working memory". More of it "isn't automatically better": as the token count grows, "accuracy and recall degrade", which Anthropic calls **context rot** ([Context windows § How the context window works](https://platform.claude.com/docs/en/build-with-claude/context-windows#how-the-context-window-works)). Its engineering guide therefore treats context as "a finite resource with diminishing marginal returns", and its aim is "the smallest possible set of high-signal tokens" for the task ([Effective context engineering § The anatomy of effective context](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#the-anatomy-of-effective-context)).

The window is measured in **tokens**, the units a model reads. A token can be a word, part of a word or a single character. On earlier Claude models a token is about 3.5 English characters. Newer models use a tokenizer that produces about 30% more tokens for the same text ([Glossary § Tokens](https://platform.claude.com/docs/en/about-claude/glossary#tokens)). The token-counting endpoint gives a count for the model you name, and that count is still "an estimate" ([Token counting § How to count message tokens](https://platform.claude.com/docs/en/build-with-claude/token-counting#how-to-count-message-tokens)).

A **context budget** is the share of the window you plan for one input. Managing it has four steps:

1. **Estimate.** Measure the input in characters and convert to tokens. Measure several real inputs, not one.
2. **Shrink.** Drop what the model does not need (see [What the digest keeps](what-the-digest-keeps.md)), and clip any single record that is too long.
3. **Split.** If the input is still too large, divide it at record boundaries and send it in pages or batches.
4. **Cap.** Set an upper limit on any tool output, and when the limit is hit, tell the model how to ask for less.

For example, a 3.0 MB session log, filtered down to its conversation, is a 79,102-character digest. At 3.5 characters per token that is about 22,600 tokens, and on a newer tokenizer about 29,000. Both fit in one request.

Here is what happens past the limit: "If the input alone already exceeds the model's context window, the API returns a 400 `invalid_request_error` ('prompt is too long')". If input plus `max_tokens` exceeds the window, newer models accept the request but may stop with `stop_reason: "model_context_window_exceeded"` ([Context windows § Context window overflow behavior](https://platform.claude.com/docs/en/build-with-claude/context-windows#context-window-overflow-behavior)). Both failures arrive at run time, after the pipeline has already built the input.

**What `text[:N]` does not do.** Cutting at a fixed length keeps the input under the limit, but it gives no signal that anything was cut, and it always throws away the end.

### Rules

**Clip head and tail, and say how much you cut.** A long explanation usually ends with its conclusion, so a head-only cut removes the one sentence that matters. Clipping a 175-character comparison to 60 characters:

```
head only:  Option A keeps one table; option B splits by tenant and cost...
head+tail:  Option A keeps one table; opti [...cut 115 chars...] ion. Recommendation: option B.
```

The marker tells the model how much evidence is missing. A cut of 5 characters loses nothing that matters, while a cut of 14,000 means any rationale it infers from the rest is unverified. A bare `...` looks like the writer's own style.

**Split at record boundaries, and give an oversized record a page of its own.** Fill a page with whole records until the next one would pass the cap, then start a new page. A record larger than the cap goes on a page by itself, so nothing is cut or dropped:

```
page 1 of 3: ['a30', 'b30']
page 2 of 3: ['c90']
page 3 of 3: ['d20']
```

The "of 3" tells the caller how many pages to ask for.

**Cap tool output, and make the error name the fix.** Anthropic recommends "pagination, range selection, filtering, and/or truncation with sensible default parameter values" for any tool response that could use a lot of context. Claude Code limits tool responses to 25,000 tokens by default. When a response is cut, "steer agents with helpful instructions" ([Writing effective tools for agents § Optimizing tool responses for token efficiency](https://www.anthropic.com/engineering/writing-tools-for-agents#optimizing-tool-responses-for-token-efficiency)). "140,000 chars is over 100,000; ask for fewer files" leads to a smaller request. A silently truncated listing looks complete and is not.

**Size a batch to fit one context, and carry state between batches on disk.** If a job reads many inputs that must be judged consistently, put as many in one request as fit with room to spare. Write what later batches need, such as the category names already used, to files. A later batch then reads it back instead of relying on a context that may have been summarized and lost the detail ([Effective context engineering § Compaction](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#compaction)).

**Put long inputs first and the question last.** For inputs of 20,000 tokens or more, Anthropic advises placing the documents "near the top of your prompt", above instructions and examples. In its tests, putting the query at the end improved quality "by up to 30 percent" ([Prompting best practices § Long context prompting](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/long-context-tips#long-context-prompting)).

## In this repo

Every input the repo builds for a model is sized by code before the model sees it. A transcript becomes a digest with clipped entries. Code is shown file by file under a cap, and history is paged. A `/learning-curve` run takes at most five sessions. The repo-wide convention is one limit, `_MAX_CHARS = 100_000`, described as "one model read" (`6c3f50b:learning_curve/code.py:L83`).

### Map

| Budget step | Code | Job |
|---|---|---|
| Shrink: clip | `transcript._clip`, `_MAX_ENTRY = 8000` (`6c3f50b:learning_curve/transcript.py:L14`, `6c3f50b:learning_curve/transcript.py:L27-35`) | Keep 4,000 characters of head and 4,000 of tail, with a `[...cut N chars...]` marker |
| Cap | `code.files` (`6c3f50b:learning_curve/code.py:L113-116`) | Refuse output over the limit: `ask for fewer files` |
| Split | `code.history` (`6c3f50b:learning_curve/code.py:L138-149`) | Whole commits per page, `page N of M` header |
| Batch | `/learning-curve` step 2 (`6c3f50b:skills/learning-curve/SKILL.md:L31`) | First five queued sessions per run |

### Traced flow: one long message into the digest

1. **Estimate.** ADR 0023 measured one session's digest at 82,000 characters, with one 16,000-character entry making up 20% of it (`6c3f50b:docs/decisions/0023-cap-each-digest-entry-at-2-000-characters-keeping-the-head.md:L14`).
2. **Shrink.** The first cap kept the first 2,000 characters of each entry. With concept notes in scope it cut 27 entries, all of them long explanations, and lost conclusions stated at the end. Decision: **an 8,000-character head+tail guard** ([ADR 0029](../../decisions/0029-cap-digest-entries-at-an-8-000-character-head-tail-guard.md)). The options were the old cap, the guard, and no cap at all, which would let a pasted log flood the digest. The tradeoff accepted: a digest about 10-12% larger.
3. **Clip.** `_clip` keeps `text[:half]` and `text[-half:]` with the cut size between them (`6c3f50b:learning_curve/transcript.py:L32-35`). The entry keeps its `L<n>` header, so the model can cite the full line.

The batch cap follows the same reasoning. Decision: **five sessions per run** ([ADR 0065](../../decisions/0065-cap-each-learning-curve-run-at-5-sessions-in-the-skill.md)). Fourteen queued sessions came to about 430,000 characters of digest, likely forcing a compaction mid-run. That compaction would lose which categories had already been used. Later batches read the categories back from notes on disk.

Paging replaced a refusal. `history` first refused output over the cap, like `files` still does, which failed for one file whose history alone passed it. It now splits at commit boundaries (commit `37c6ef4`, `6c3f50b:learning_curve/code.py:L141-146`).

Notes: [Batch size is a context budget; consistency crosses batches through disk](../../concepts/batch-size-is-a-context-budget-consistency-crosses-batches-t.md), [Cap tool output at one model read, and say how to ask for less](../../concepts/cap-tool-output-at-one-model-read-and-say-how-to-ask-for-les.md), [Estimate tokens at about 4 characters each](../../concepts/estimate-tokens-at-about-4-characters-each.md), [Split pages at record boundaries; an oversized record gets its own page](../../concepts/split-pages-at-record-boundaries-an-oversized-record-gets-it.md), [Clip head and tail, since a message ends on its conclusion](../../concepts/clip-head-and-tail-since-a-message-ends-on-its-conclusion.md)

## Footnotes

- ADR 0023 estimated tokens at about 4 characters each. The glossary's 3.5 for earlier models, and fewer characters per token on newer ones, put the same digest at 20-30% more tokens than that.
- `_MAX_CHARS` counts characters, not tokens: 100,000 characters is about 28,600 tokens at 3.5 characters each. The limit is a convention sized to one read, not a measured one.

## Sources

- [Context windows § How the context window works](https://platform.claude.com/docs/en/build-with-claude/context-windows#how-the-context-window-works), accessed 2026-12-29
- [Context windows § Context window overflow behavior](https://platform.claude.com/docs/en/build-with-claude/context-windows#context-window-overflow-behavior), accessed 2026-12-29
- [Glossary § Tokens](https://platform.claude.com/docs/en/about-claude/glossary#tokens), accessed 2026-12-29
- [Token counting § How to count message tokens](https://platform.claude.com/docs/en/build-with-claude/token-counting#how-to-count-message-tokens), accessed 2026-12-29
- [Effective context engineering for AI agents § The anatomy of effective context](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#the-anatomy-of-effective-context), accessed 2026-12-29
- [Effective context engineering for AI agents § Compaction](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#compaction), accessed 2026-12-29
- [Writing effective tools for agents § Optimizing tool responses for token efficiency](https://www.anthropic.com/engineering/writing-tools-for-agents#optimizing-tool-responses-for-token-efficiency), accessed 2026-12-29
- [Prompting best practices § Long context prompting](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/long-context-tips#long-context-prompting), accessed 2026-12-29
