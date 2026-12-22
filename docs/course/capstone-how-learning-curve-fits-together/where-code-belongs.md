# Where code belongs

## A decision procedure

For any new behavior, answer in order. The first "yes" places it.

1. **Does it run with no user and no model, on an event?** A hook in `hooks/hooks.json`, calling a `course` subcommand. It must fail open (chapter 1, Hooks).
2. **Does it need judgment: what matters, how to word it, which file to read?** A skill, in `skills/<name>/SKILL.md`. It proposes JSON; it never writes to `docs/` (chapter 1, Skills).
3. **Is it a rule a payload must satisfy?** A field type, constraint or model validator in `models.py`. If it needs outside state, a validation-context key built by the CLI (chapter 3).
4. **Is it reading a new kind of source?** A digest module like `transcript.py` or `code.py`: one function that numbers the source and is also the one that checks refs into it (chapter 2).
5. **Is it writing a new kind of file?** A writer that plans first, then creates with `'x'` (chapter 5).
6. **Is it a command the model or user runs?** A module with `main(argv) -> int`, errors as JSON on stdout, one `sys.exit` line (chapter 4). `course session-end` is the exception: it logs a failure to stderr and returns 0, because a hook must not disturb session exit.
7. **Is it a helper two commands need?** `cli.py` for loading and errors, `text.py` for strings.

Then: a test in `tests/` that calls the code in-process, and the gate (chapters 6, 8).

## Worked example: a third input path, pull request comments

Say the course should learn from review comments on a pull request.

| Question | Answer | Placement |
|---|---|---|
| Event-driven? | No: the user runs it after a review | No hook |
| Judgment? | Yes: which comments teach something | A skill, `/pr-lessons` |
| New rule? | A `pr` source kind already exists (`ca471b1:learning_curve/models.py:L28`); a ref must name a real comment | A context key, e.g. `comment_ids`, read by a new `Source` validator |
| New source? | Yes | `pr.py`: fetch comments at one PR state, print them numbered, build the context |
| New file type? | No: notes and ADRs | Reuse `notes` and `adr` |
| New command? | `pr fetch`, `pr refs` | `main(argv) -> int` in `pr.py` |

The input rules from [Data flow](data-flow.md) still apply: snapshot the comments, give them stable positions, and join `notes` through validation context, not a new flag on it ([ADR 0091](../../decisions/0091-make-session-optional-instead-of-adding-a-code-flag.md)).

## What not to do

- **A skill writes to `docs/`.** It skips every check. Stage JSON and call a CLI.
- **A check in the CLI instead of the model.** It splits the rules across two places: a payload can pass the model and fail the CLI, and any other entry point skips the check.
- **A second numbering function.** The function that numbers a source must be the one that checks refs into it (`ca471b1:learning_curve/code.py:L17-21`).
- **An import from a lower layer to a higher one.** It risks a circular import; see [Module responsibilities](module-responsibilities.md).
