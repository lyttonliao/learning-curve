# Where code belongs

## The concept

Most changes are a new rule, a new input or a new kind of output, and each can be written in several places that all pass the first test. Put it in the wrong one and the code still runs, but the rule is skipped by another entry point, rejects after a write has happened, or drags I/O into code that was cheap to test.

### What a placement decision is

Placing code means choosing the stage of the data flow and the layer of the module graph it joins, before writing it. The [Data flow](data-flow.md) section gives the stages (enter, snapshot, validate, plan, store, report); [Module responsibilities](module-responsibilities.md) gives the layers and the rule that imports point toward the core. A placement decision answers four questions in order:

1. **What does it need?** List its inputs: the payload only, outside state (a file, a database row, the clock), a user's choice, or judgment no code can make.
2. **Which stage owns that?** A rule about the input's shape or content belongs to Validate. A rule that needs outside state is still a Validate or Plan rule, given that state by the caller. Talking to the outside world (disk, network, a subprocess) belongs to an adapter, the layer that converts between the app's own data and an external system ([The Clean Architecture § Interface Adapters](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html#interface-adapters)). Reading argv or a request belongs to an entry point.
3. **Which module answers that question already?** Join it if its one-line responsibility still holds with the new code; otherwise, a new module at the same layer.
4. **Do the imports still point one way?** If the new code makes a lower module import a higher one, it is in the wrong layer, or it needs a helper moved down.

The service layer of a typical app, for example, holds orchestration (fetch, validate against stored state, commit), which "don't have anything to do with having a web API endpoint": a CLI over the same app would need them too ([Architecture Patterns with Python § Introducing a service layer](https://www.cosmicpython.com/book/chapter_04_service_layer.html#_introducing_a_service_layer_and_using_fakerepository_to_unit_test_it)).

A worked placement. The [Data flow](data-flow.md) example saves titles as Markdown files, and a new rule arrives: a file's slug may be at most 15 characters. The rule needs only the planned path, so it belongs in Plan, beside the "name taken" check:

```
    taken = [f"{path} exists" for path, _ in plans if path.exists()]
    taken += [f"{path.name}: slug over 15 chars" for path, _ in plans if len(path.stem) > 15]
```

```
$ python in_plan.py long.json out        # [{"title": "Fixtures"}, {"title": "Proving a test fails"}]
{"errors": ["proving-a-test-fails.md: slug over 15 chars"]}
```

`ls out` prints nothing: no file was written.

The same rule placed in `store`, the function nearest the file name, also rejects the bad item, but after the first write:

```
def store(plans):
    for path, text in plans:
        if len(path.stem) > 15:
            raise ValueError([f"{path.name}: slug over 15 chars"])
        with path.open("x") as f:
            f.write(text)
```

```
$ python in_store.py long.json out
Traceback (most recent call last):
  ...
ValueError: ['proving-a-test-fails.md: slug over 15 chars']
$ ls out
fixtures.md
```

Half the batch is on disk, the error is a traceback instead of the JSON the caller reads, and a rerun now fails on `fixtures.md exists`.

**What a framework's layout does not decide.** A framework's directories (`controllers/`, `models/`, `routes/`) say where a file of each kind lives. They do not say which kind of code a new rule is: the slug check above could sit in a controller, a model or a storage helper, and only the stage it needs decides.

### Rules

**A rule about the data goes where the data is checked, never in an entry point.** Put a check in one command's handler and every other way into the app skips it: a second command, a job, a test that calls the core. In the flow above, a check in `main` would be skipped by any caller of `plan`.

**A rule that can reject runs before the first effect.** The worked example is this rule: Plan rejects with nothing written; Store rejects with half a batch written. When in doubt between two stages, pick the earlier one that has the inputs.

**Outside state comes in from the caller; the core does not fetch it.** A rule that needs to know whether a file exists can take that question as a parameter instead of calling the disk itself. The caller passes the real check; a test passes a fake:

```
def plan(titles, out, exists=Path.exists):  # the core asks; the caller decides how
    ...
    taken = [f"{path.name} exists" for path, _ in plans if exists(path)]

plan(["Fixtures"], Path("out"), exists=lambda p: False)
plan(["Fixtures"], Path("out"), exists=lambda p: p.name == "fixtures.md")
```

```
[(PosixPath('out/fixtures.md'), '# Fixtures\n')]
['fixtures.md exists']
```

The second call raises `ValueError` with that list, with no file on disk. The same idea at a larger scale is a repository interface the service layer depends on, with a fake for tests ([Architecture Patterns with Python § The DIP in action](https://www.cosmicpython.com/book/chapter_04_service_layer.html#_the_dip_in_action)).

**A helper two modules need goes below both.** Not in whichever module had it first; see [Module responsibilities](module-responsibilities.md).

## In this repo

learning-curve has three kinds of code beyond the Python package: hooks that run on an event, skills that hold the model's judgment, and the CLIs that check and write. Its one placement rule above all others: a skill proposes JSON and a CLI writes, so nothing reaches `docs/` without validation (`6c3f50b:README.md:L41`).

### Map: the questions, for this repo

For any new behavior, answer in order. The first "yes" places it.

1. **Does it run with no user and no model, on an event?** A hook in `hooks/hooks.json`, calling a `course` subcommand. It must fail open ([Hooks](../building-claude-code-plugins/hooks.md)).
2. **Does it need judgment: what matters, how to word it, which file to read?** A skill, in `skills/<name>/SKILL.md`. It proposes JSON; it never writes to `docs/` ([Skills](../building-claude-code-plugins/skills.md)).
3. **Is it a rule a payload must satisfy?** A field type, constraint or model validator in `models.py`. If it needs outside state, a validation-context key built by the CLI ([Validation context](../data-validation-with-pydantic/validation-context.md)).
4. **Is it reading a new kind of source?** A source module like `transcript.py` or `code.py`: one function that numbers the source and is also the one that checks refs into it ([Citing code at a commit](../trusting-llm-output/citing-code-at-a-commit.md)).
5. **Is it writing a new kind of file?** A writer that plans first, then creates with `'x'` ([Create-or-fail](../safe-file-writes/create-or-fail.md)).
6. **Is it a command the model or user runs?** A module with `main(argv) -> int`, errors as JSON on stdout, one `sys.exit` line ([Exit codes](../building-python-clis/exit-codes.md)). `course session-end` is the exception: it logs a failure to stderr and returns 0, because a hook must not disturb session exit (`6c3f50b:learning_curve/course.py:L235-244`).
7. **Is it a helper two commands need?** `cli.py` for loading a payload, `errors.py` for the error shape, `text.py` for strings.

Then: a test in `tests/` that calls the code in-process ([Testing a CLI in-process](../testing-with-pytest/testing-a-cli-in-process.md)), and the gate ([One gate command](../python-project-tooling/one-gate-command.md)).

The concept's rule that outside state comes in from the caller is how question 3 works here. `code_context` puts a `line_count(sha, path)` function in the validation context (`6c3f50b:learning_curve/code.py:L67-80`), and `Source` calls it for each code ref (`6c3f50b:learning_curve/models.py:L83-99`). `models.py` never runs git; its tests pass `fake_line_count` instead (`6c3f50b:tests/test_models.py:L159-174`).

### Traced placement: a third input path, pull request comments

Say the course should learn from review comments on a pull request.

| Question | Answer | Placement |
|---|---|---|
| Event-driven? | No: the user runs it after a review | No hook |
| Judgment? | Yes: which comments teach something | A skill, `/pr-lessons` |
| New rule? | A `pr` source kind already exists (`6c3f50b:learning_curve/models.py:L28`); a ref must name a real comment | A context key, such as `comment_ids`, read by a new `Source` validator |
| New source? | Yes | `pr.py`: fetch comments at one PR state, print them numbered, build the context |
| New file type? | No: notes and ADRs | Reuse `notes` and `adr` |
| New command? | `pr fetch`, `pr refs` | `main(argv) -> int` in `pr.py` |

The data-flow rules still apply: snapshot the comments, give them stable positions, and join `notes` at Validate through validation context, not a new flag on it ([ADR 0091](../../decisions/0091-make-session-optional-instead-of-adding-a-code-flag.md)).

### Placements this repo rules out

- **A skill writes to `docs/`.** It skips every check. Stage JSON and call a CLI.
- **A payload check in a CLI instead of the model.** It splits the rules across two places: a payload can pass the model and fail the CLI, and any other entry point skips the check. The CLIs keep only checks that need run state, such as a missing `--session` (`6c3f50b:learning_curve/notes.py:L40-46`).
- **A second numbering function.** The function that numbers a source must be the one that checks refs into it: `blob_lines` is "the single source of line numbers for both the digest and the code-ref check" (`6c3f50b:learning_curve/code.py:L19-30`).
- **An import from a lower layer to a higher one.** It risks a circular import; see [Module responsibilities](module-responsibilities.md).

Notes: [Check a shared precondition once, where it is first needed](../../concepts/check-a-shared-precondition-once-where-it-is-first-needed.md), [Catch at each step only the failures that step can raise](../../concepts/catch-at-each-step-only-the-failures-that-step-can-raise.md), [A plugin ships hooks; a bare skill is instructions only](../../concepts/a-plugin-ships-hooks-a-bare-skill-is-instructions-only.md)

## Sources

- [The Clean Architecture § Interface Adapters](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html#interface-adapters), accessed 2026-12-27
- [Architecture Patterns with Python, ch. 4 § Introducing a service layer, and using FakeRepository to unit test it](https://www.cosmicpython.com/book/chapter_04_service_layer.html#_introducing_a_service_layer_and_using_fakerepository_to_unit_test_it), accessed 2026-12-27
- [Architecture Patterns with Python, ch. 4 § The DIP in action](https://www.cosmicpython.com/book/chapter_04_service_layer.html#_the_dip_in_action), accessed 2026-12-27
