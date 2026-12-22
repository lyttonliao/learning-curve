# Trusting LLM output

learning-curve's skills ask a model to read a transcript or a codebase and propose records: ADRs and concept notes. The model is good at judgment (what mattered, how to say it) and unreliable at the rest: it can emit malformed JSON, drop a required field, or cite a line that does not say what it claims. Everything the repo writes goes through code that checks the model's output before it lands on disk. This chapter is that boundary.

## What the topic is made of

Four ideas, each catching a different failure:

| Failure | Idea | Where it is caught |
|---|---|---|
| Output is not the shape the program needs | Structured output | A schema the output must match |
| Output has the shape but breaks a rule | Validate, then retry | Validation errors fed back to the model |
| A claim has no support | Grounding claims in citations | Every record cites where it came from, and code checks the citation exists |
| A code citation drifts as the code changes | Citing code at a commit | Refs pinned to an immutable commit |

The split under all four: the model proposes, code decides. Without schema enforcement, Anthropic's docs say, a program can "get invalid JSON, missing fields, inconsistent types, or other schema violations, even with careful prompting" ([Structured outputs § Why use structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#why-use-structured-outputs)); this repo's skills run inside Claude Code, not through that API feature, so it handles those violations itself.

## Sections

1. [Structured output](structured-output.md) (used): a schema the model writes to.
2. [Validate, then retry](validate-then-retry.md) (used): turning validation errors into the model's next attempt.
3. [Grounding claims in citations](grounding-claims-in-citations.md) (used): every record names its evidence.
4. [Citing code at a commit](citing-code-at-a-commit.md) (used): git refs that never move.

Pydantic, the library behind the checks, gets its own chapter next.

## Sources

- [Structured outputs § Why use structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#why-use-structured-outputs), accessed 2026-12-18
