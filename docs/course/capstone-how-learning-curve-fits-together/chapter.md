# Capstone: how learning-curve fits together

Knowing each technique an app uses is not the same as knowing the app. To change it safely you need its architecture: the path an input takes to storage, which module owns each step, and where a new piece of code should go so the rest keeps holding.

## The model

An app's architecture can be read as two views of the same code. The **data flow** follows one input through stages: an entry point receives it, it is snapshotted, validated, planned into effects, stored, and the result reported. The **module graph** shows which module owns each stage and which way imports point: from entry points down to a core of leaf modules that import nothing else in the package. **Placement** uses both: a new rule, input or output joins the stage that has what it needs, in a module whose imports still point one way. The **decision log** records why each piece has the shape it has, so a later change can tell a choice still in force from one whose reason is gone.

| Part of the model | Question | Section |
|---|---|---|
| Data flow | Where does an input enter, become trusted, and get written? | Data flow |
| Module graph | Which module owns what, and which way do imports run? | Module responsibilities |
| Placement | Where does a new piece of code go? | Where code belongs |
| Decision log | Why is it built this way, and is that still true? | Recording decisions |

This chapter is the one whose topic is this codebase. The earlier chapters each taught one technique on its own; here they meet as one app. learning-curve turns development work into a course: a Claude Code session transcript or the committed code goes in, a model proposes ADRs and concept notes as JSON, and code checks every proposal against the source it cites before writing Markdown to `docs/`. One rule holds everywhere: **the model never writes to `docs/` directly**. A skill stages JSON in `.course/staged/`; a CLI validates it and writes every file or none (`6c3f50b:README.md:L41`).

## Sections

1. [Data flow](data-flow.md) (used): the data flow, its six stages, and the session and code paths that meet at Validate.
2. [Module responsibilities](module-responsibilities.md) (used): the module graph, leaf modules, and why an import cycle fails.
3. [Where code belongs](where-code-belongs.md) (used): placement, as four questions, then this repo's decision list.
4. [Recording decisions](recording-decisions.md) (used): why the code has its shape: architecture decision records, superseding, and triggers that reopen a decision.

## Sources

The general parts draw on the book *Architecture Patterns with Python* ([cosmicpython.com](https://www.cosmicpython.com/book/preface.html#preface)), Robert C. Martin's [The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html#the-dependency-rule), and the Python 3.12 docs on the import system. Each section lists the pages it cites.

- [Architecture Patterns with Python § Preface](https://www.cosmicpython.com/book/preface.html#preface), accessed 2026-12-27
- [The Clean Architecture § The Dependency Rule](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html#the-dependency-rule), accessed 2026-12-27
