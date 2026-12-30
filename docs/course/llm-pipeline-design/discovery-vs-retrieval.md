# Discovery vs retrieval

## The concept

When a corpus is too big to read in one request, the usual answer is retrieval: index it, find the parts that match the question, and send only those. That works when you can state the question. If the job is to find what matters, and you don't yet know what that is, there is no question to match against, and retrieval returns only what resembles the words you happened to type.

### What the two tasks are

**Retrieval** answers a question that can be stated. Retrieval-augmented generation (RAG) prepares a corpus by splitting it into chunks of "no more than a few hundred tokens". An embedding model turns each chunk into a vector, and the vectors are stored in a database searched "by semantic similarity". At run time, the user's query selects the most similar chunks, and only those go into the prompt ([Contextual retrieval § A primer on RAG](https://www.anthropic.com/news/contextual-retrieval#a-primer-on-rag-scaling-to-larger-knowledge-bases)). It has four steps:

1. **Chunk** the corpus.
2. **Index** each chunk, as embeddings, keyword statistics or both.
3. **Query**: rank the chunks against the question.
4. **Generate** from the top few.

**Discovery** has no question beyond "what here matters?": the decisions in a meeting log, the mistakes in a code review, the concepts a session taught. No step 3 is possible, because nothing in the corpus resembles "important". Discovery has to read every part:

1. **Split** the corpus at record boundaries into parts that each fit one context (see [Context budgets](context-budgets.md)).
2. **Read** each part in full and extract candidates. The parts are independent, so they can run in parallel. Anthropic calls this "sectioning": "breaking a task into independent subtasks run in parallel" ([Building effective agents § Workflow: Parallelization](https://www.anthropic.com/engineering/building-effective-agents#workflow-parallelization)).
3. **Merge** the candidates from all parts, remove duplicates, and rank them.

As an example, five chunks from a coding session go into a keyword ranker that scores each chunk by the words it shares with the query:

```
1  Switched the slug check from re.match to re.fullmatch so trailing junk fails.
2  User: why does the test pass even when I delete the function? Assistant: it never asserts the error.
3  Added a regex for ADR file names, NNNN-slug.md.
4  Bumped ruff and reformatted two files.
5  User thought a set keeps insertion order; it does not, so dict.fromkeys was used.
```

```
regex: [1, 3]
what did the developer get wrong: [1, 2]
```

The stated question works: both regex chunks come back. The discovery question fails. It returns chunk 1 for sharing "the" and "did", finds chunk 2 by accident, and misses chunk 5, the clearest misconception in the set. "Wrong" is not a word in it. An embedding ranker matches by meaning rather than spelling, but it still ranks by resemblance to the query, and a mistake does not resemble the word "mistake".

**What a longer prompt does not do.** It doesn't need to be clever. "If your knowledge base is smaller than 200,000 tokens (about 500 pages of material), you can just include the entire knowledge base in the prompt", with no RAG at all ([Contextual retrieval § A note on simply using a longer prompt](https://www.anthropic.com/news/contextual-retrieval#a-note-on-simply-using-a-longer-prompt)). Splitting is only needed when the whole corpus does not fit.

### Rules

**Choose by the question.** If you can write the query before you see the answer ("quiz me on regex", "what does the error TS-999 mean"), retrieve. If the task is to find what is there, read everything. A pipeline can do both: discovery writes notes, and retrieval later searches those notes.

**If it fits, send it whole.** A corpus under the context budget needs no index, no chunking and no retrieval step to get wrong. Add search when the corpus outgrows one request, not before.

**For discovery, split, read every part, then merge in code.** Each part needs the same instructions and the same output schema, so the merge step can compare candidates. The merge is where duplicates across parts meet. Plan it from the start; see [Updates and duplicates](updates-and-duplicates.md).

**For retrieval, match exact terms as well as meaning.** Embeddings "can miss crucial exact matches": a search for an error code may return error codes in general and miss "TS-999". Anthropic's fix combines embeddings with BM25 keyword ranking and merges the two result lists ([Contextual retrieval § A primer on RAG](https://www.anthropic.com/news/contextual-retrieval#a-primer-on-rag-scaling-to-larger-knowledge-bases)).

**Let an agent retrieve just in time.** An agent with tools need not get its context up front. It can keep "lightweight identifiers (file paths, stored queries, web links, etc.)" and load what it needs when it needs it, as Claude Code does with `glob` and `grep` ([Effective context engineering § Context retrieval and agentic search](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#context-retrieval-and-agentic-search)). The question then forms during the work, which a single up-front query cannot do.

## In this repo

Both of the repo's model jobs are discovery: find what a session taught, and find what a codebase relies on. Neither uses retrieval. The repo-wide rule, from DESIGN: "None: the model reads whole digests. Add search only when notes outgrow one request" (`6c3f50b:DESIGN.md:L177`).

### Map

| Job | Corpus | How it is read |
|---|---|---|
| `/learning-curve` | One session's digest, about 15,000-30,000 tokens | Whole, one session at a time (`6c3f50b:skills/learning-curve/SKILL.md:L39`) |
| `/code-lessons` | A repository's code and history | Split into areas, one subagent per area, every file and every history page (`6c3f50b:skills/code-lessons/SKILL.md:L32-35`) |
| Merge | Candidates from every area | The main agent pools, merges and ranks them (`6c3f50b:skills/code-lessons/SKILL.md:L38`) |

### Traced flow: harvesting a repository

1. **Split.** `/code-lessons` splits the tree into areas: one per module or top-level directory, plus tests, config and design docs (`6c3f50b:skills/code-lessons/SKILL.md:L27`).
2. **Read every part.** One subagent per area, in parallel, runs `code files` for every file and `code history` for every page that the `page N of M` header names (`6c3f50b:skills/code-lessons/SKILL.md:L34-35`). Decision: **one subagent per area, history paged** ([ADR 0103](../../decisions/0103-holistic-harvest-fans-out-one-subagent-per-area-history-page.md)). The options were filtering commit messages once they passed the cap, which can drop a terse commit that mattered, and refusing output past the cap. The tradeoff accepted: cost grows with the number of areas, and merging across subagents "becomes load-bearing".
3. **Merge.** Each subagent stages its candidates, matched against the list of existing notes, and the main agent merges them (`6c3f50b:skills/code-lessons/SKILL.md:L38`).

For a session, the same choice was made earlier and more simply. Decision: **read every chunk, no RAG or embeddings** ([ADR 0031](../../decisions/0031-read-the-whole-digest-for-extraction-no-rag-or-embeddings.md)). Its tradeoff gives the reason: "importance has no embedding signature, so retrieval cannot find what nobody asked about".

Notes: [Retrieval needs a query; discovery means reading everything](../../concepts/retrieval-needs-a-query-discovery-means-reading-everything.md), [Lessons in code nobody discussed never reach a transcript](../../concepts/lessons-in-code-nobody-discussed-never-reach-a-transcript.md), [A transcript holds what code cannot: the why and the mistakes](../../concepts/a-transcript-holds-what-code-cannot-the-why-and-the-mistakes.md)

## Sources

- [Contextual retrieval § A primer on RAG: scaling to larger knowledge bases](https://www.anthropic.com/news/contextual-retrieval#a-primer-on-rag-scaling-to-larger-knowledge-bases), accessed 2026-12-29
- [Contextual retrieval § A note on simply using a longer prompt](https://www.anthropic.com/news/contextual-retrieval#a-note-on-simply-using-a-longer-prompt), accessed 2026-12-29
- [Building effective agents § Workflow: Parallelization](https://www.anthropic.com/engineering/building-effective-agents#workflow-parallelization), accessed 2026-12-29
- [Effective context engineering for AI agents § Context retrieval and agentic search](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents#context-retrieval-and-agentic-search), accessed 2026-12-29
