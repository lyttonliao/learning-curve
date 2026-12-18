# Capstone: how learning-curve fits together

The earlier chapters each took one topic: plugins, trusting model output, Pydantic, CLIs, safe writes, tests, evals, tooling. This chapter puts them back together as one app: where data enters, which module owns each step, which way the imports run, and how to decide where a new piece of code goes.

## What the app is

learning-curve turns development work into a course. Raw material comes in two ways: a Claude Code session transcript, or the committed code. A model reads it and proposes records: ADRs and concept notes as JSON. Code checks every proposal against the source it cites, and only then writes Markdown to `docs/`. Chapter openings like this one are written by the model directly, then checked with the same citation rule.

One rule holds everywhere: **the model never writes to `docs/` directly**. A skill stages JSON in `.course/staged/`; a CLI validates and writes it (`ca471b1:README.md:L32`).

## Sections

1. [Data flow](data-flow.md): the session path and the code path, from input to a written note.
2. [Module responsibilities](module-responsibilities.md): which module owns what, and which way imports run.
3. [Where code belongs](where-code-belongs.md): a decision procedure for new code.

## Sources

None; this chapter is about this repo. Section 2 cites the Python import system.
