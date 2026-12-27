# Trusting LLM output

A program that hands work to a language model gets back text it did not write and cannot predict. Even with a schema enforced, a reply can miss its shape "in rare cases" ([Structured outputs § How structured outputs work](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#how-it-works)), and a reply that has the shape can still state what its input never said. Model output is untrusted input, and has to be checked before the program acts on it.

## The model

The model proposes; code decides. A reply passes four gates before it is used. Its **shape** is fixed by a schema the program owns, sent with the request or written into the prompt. Its **content** is validated against that schema and the program's rules, and every error goes back to the model as its next prompt, until it passes or a retry budget runs out. Each **claim** carries a pointer into the evidence the model was given: code checks that the pointer lands on something real, and a reader checks that what is there supports the claim. A pointer into **code** names a commit, so it cannot drift as the file changes, and a drift review catches the claims the code has since outgrown.

| Part of the model | Question | Section |
|---|---|---|
| Shape | How does the program get fields, not prose? | Structured output |
| Content, and the loop | What happens when a reply fails the check? | Validate, then retry |
| Claims | How does a reader know a claim came from the input? | Grounding claims in citations |
| Pointers into code | How does a code citation keep pointing at the lines it meant? | Citing code at a commit |

learning-curve's skills ask a model to read a transcript or a codebase and stage ADRs and concept notes as JSON. Every record goes through a CLI that validates it, checks each citation against the digest or git, and prints its errors as JSON for the model's retry; nothing reaches `docs/` until it passes. The Pydantic side of those checks is [Data validation with Pydantic](../data-validation-with-pydantic/chapter.md); this chapter is the boundary they enforce.

## Sections

1. [Structured output](structured-output.md) (used): shape.
2. [Validate, then retry](validate-then-retry.md) (used): content, and the loop.
3. [Grounding claims in citations](grounding-claims-in-citations.md) (used): claims.
4. [Citing code at a commit](citing-code-at-a-commit.md) (used): pointers into code.

## Sources

- [Structured outputs § How structured outputs work](https://platform.claude.com/docs/en/build-with-claude/structured-outputs#how-it-works), accessed 2026-12-27
