# LLM pipeline design

A program that uses a language model to process real data (logs, documents, a codebase) is mostly ordinary code around a few model calls. Where those calls sit, what they are given and how their output is stored decides whether the result is cheap, repeatable and trustworthy, or none of those.

## The model

An LLM pipeline moves data through five parts. **Code and model** split the work: code does every step with a rule, and the model does only the judgment. An **input** is built for one model read: chosen from the source that holds the evidence, filtered to the signal, sized to a context budget, and either read whole or found by retrieval. The model's output becomes **records** of a fixed size and classification. Each record is **matched** against what is already stored, so a repeat updates instead of duplicating, and it carries its **provenance**: what it came from and who stands behind it. Finally, the **stored data evolves** as the schema changes, without losing the records already written.

| Part of the model | Question | Section |
|---|---|---|
| Code and model | Which steps go to the model, and which stay in code? | Code vs model |
| Input: size | How much can one request hold, and what if the input is bigger? | Context budgets |
| Input: reach | Do I search for the relevant part, or read all of it? | Discovery vs retrieval |
| Input: content | What does the model see of a raw source? | What the digest keeps |
| Records | How big is one record, and where does it sit? | Note granularity |
| Matching | What happens when the same thing arrives twice? | Updates and duplicates |
| Provenance | Where did a record come from, and who stands behind it? | Provenance |
| Stored data | How does the schema change without breaking old records? | Evolving stored data |

learning-curve is such a pipeline twice over: it turns session transcripts and a codebase into concept notes and decision records. The hook, the digests, the validators and the writers are code; finding and grading concepts is the model's job, through skills. Its input and output checks are the subject of [Trusting LLM output](../trusting-llm-output/chapter.md); this chapter is the shape of the pipeline around them.

## Sections

1. [Code vs model](code-vs-model.md) (used): code and model; gather, judge, check, compute.
2. [Context budgets](context-budgets.md) (used): input size; tokens, clipping, paging, output caps, batches.
3. [Discovery vs retrieval](discovery-vs-retrieval.md) (used): input reach; when retrieval fits and when every part must be read.
4. [What the digest keeps](what-the-digest-keeps.md) (used): input content; building a filtered, citable view of a raw source.
5. [Note granularity](note-granularity.md) (used): records; one idea per record, a bar at extraction, categories and tags.
6. [Updates and duplicates](updates-and-duplicates.md) (used): matching; idempotent inputs, record linkage, merge rules.
7. [Provenance](provenance.md) (used): provenance; derivation, attribution and versions.
8. [Evolving stored data](evolving-stored-data.md) (used): stored data; expand, migrate, contract.

The cited Anthropic pages are the current ones at the access date; model context sizes and tokenizers change, so recheck a number before relying on it.

## Sources

None; each section cites its own.
