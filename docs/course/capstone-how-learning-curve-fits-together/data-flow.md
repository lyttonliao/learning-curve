# Data flow

## The concept

Reading an unfamiliar app function by function tells you what each piece does, not what happens to one input. The question a change raises is usually the second one: where does this input come from, where is it checked, and where is it written?

### What a data flow is

A data flow is the path one input takes from the entry point that receives it to the storage that keeps the result, described by what the data is at each step rather than by which function runs. An entry point is the place the outside world drives the app from: a command, an HTTP route, a scheduled job, a hook ([Architecture Patterns with Python § Putting things in folders](https://www.cosmicpython.com/book/chapter_04_service_layer.html#_putting_things_in_folders_to_see_where_it_all_belongs)). Most flows that write something pass through the same six stages:

1. **Enter.** An entry point receives raw input: argv, a request body, a file, a webhook payload.
2. **Snapshot.** The input is read once into memory, or copied, so it cannot change while the run uses it.
3. **Validate.** Outside data becomes checked data. Past this stage the code works with values it trusts (see [Models and types](../data-validation-with-pydantic/models-and-types.md)).
4. **Plan.** The core decides every effect (which files, which rows, which messages) without performing any.
5. **Store.** One piece of code performs the effects.
6. **Report.** The entry point tells its caller what happened: the result, or errors in a shape the caller can act on (see [Actionable errors](../building-python-clis/actionable-errors.md)).

The service-layer pattern describes the middle the same way: get data, update the model, persist the changes ([Architecture Patterns with Python § Why is everything called a service?](https://www.cosmicpython.com/book/chapter_04_service_layer.html#why_is_everything_a_service)). The stages are a reading tool as much as a design: for any flow, ask which line performs each one.

A command that saves a JSON list of titles as Markdown files, one function per stage:

```
def parse(text):  # validate: outside data in, checked data out
    items = json.loads(text)
    errors = [f"item {i}: title missing" for i, item in enumerate(items) if not item.get("title")]
    if errors:
        raise ValueError(errors)
    return [item["title"].strip() for item in items]

def plan(titles, out):  # plan: every effect decided, nothing written
    plans = [(out / f"{t.lower().replace(' ', '-')}.md", f"# {t}\n") for t in titles]
    taken = [f"{path} exists" for path, _ in plans if path.exists()]
    if taken:
        raise ValueError(taken)
    return plans

def store(plans):  # store: the only function that writes
    for path, text in plans:
        with path.open("x") as f:
            f.write(text)

def main(argv):  # enter
    text = Path(argv[0]).read_text()  # snapshot: read the input once
    try:
        plans = plan(parse(text), Path(argv[1]))
    except ValueError as e:
        print(json.dumps({"errors": e.args[0]}))  # report
        return 1
    store(plans)
    print("\n".join(str(path) for path, _ in plans))  # report
    return 0
```

```
$ python save_notes.py good.json out     # [{"title": "Fixtures"}, {"title": "Exit codes"}]
out/fixtures.md
out/exit-codes.md
```

The same command refuses at the stage that owns the fault, before anything reaches storage:

```
$ python save_notes.py bad.json out      # [{"title": "Torn writes"}, {"title": ""}]
{"errors": ["item 1: title missing"]}
$ ls out
exit-codes.md
fixtures.md
$ python save_notes.py good.json out
{"errors": ["out/fixtures.md exists", "out/exit-codes.md exists"]}
```

`torn-writes.md` was never written, although its own item was valid: validation failed for the batch, so the flow stopped before Store. The rerun of a good file fails at Plan, again with nothing written.

**What a call graph does not show.** A call graph or stack trace shows which function called which. It does not show where the data changes form, where it becomes trusted, or which call is the only one that writes. In the example, `main` calls everything; the data flow says that `parse` is the trust boundary and `store` the one writer.

### Rules

**Snapshot the input before anything reads it twice.** A file, a branch head or a remote resource can change between two reads in one run. Read it once, or resolve a moving name to a fixed one (a branch to a commit hash, a path to a copy), and pass that along. `main` above reads `argv[0]` once and hands the text on; nothing downstream opens the file again.

**Validate once, at the entry, and pass checked values inward.** Code past the boundary does not recheck types, so every rule about the input's shape lives in one place. Data crosses a boundary in the form the inner code wants, not the form the outer layer produced ([The Clean Architecture § What data crosses the boundaries](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html#what-data-crosses-the-boundaries)): `plan` takes a list of strings, not the JSON text.

**Decide every effect before the first one.** Everything that can reject the batch (a taken name, a bad item) runs in Plan, so Store either performs every effect or never starts. The second failing run above shows it: the conflict was found with zero files written. See [All-or-nothing batches](../safe-file-writes/all-or-nothing-batches.md).

**A second entry point joins the flow, not a copy of it.** When a new input source arrives (a webhook beside the CLI, a second file format), give it its own Enter and Snapshot and hand off at Validate. A parallel path with its own checks and its own writer drifts from the first one: a rule added to one is missing from the other.

## In this repo

learning-curve has two entry flows, one from a Claude Code session transcript and one from the committed code, and one store: the Markdown files under `docs/`. The repo-wide convention is that **the model never writes to `docs/` directly**: a skill stages JSON in `.course/staged/`, and a CLI validates it, checks every citation against its source, then writes every file or none (`6c3f50b:README.md:L41`).

### Map

| Stage | Session path | Code path |
|---|---|---|
| Enter | `SessionEnd` hook runs `course session-end` (`6c3f50b:learning_curve/course.py:L194-214`) | The user starts `/code-lessons` |
| Snapshot | A transcript copy in `.course/transcripts/<id>.jsonl` (`6c3f50b:learning_curve/course.py:L206`) | A commit hash, resolved once per command (`6c3f50b:learning_curve/code.py:L261-270`); the clean-tree rule keeps it fixed across a run (`6c3f50b:skills/code-lessons/SKILL.md:L20`) |
| Citable view | `transcript`: one `L<n> <role>: <text>` entry per message, `n` the raw line (`6c3f50b:learning_curve/transcript.py:L38-65`) | `code files`: a `<sha>:<path>` header, then `L<n> <text>` per line (`6c3f50b:learning_curve/code.py:L96-116`) |
| (Model proposes) | `/learning-curve` stages `<id>-concepts.json` and decisions | `/code-lessons` stages `code-<sha>-concepts.json` |
| Validate | `notes --session <id>`: digest markers plus `code_context` | `notes` without `--session`: an empty marker set plus `code_context` (`6c3f50b:learning_curve/notes.py:L32-36`) |
| Plan, Store | `plan_concept` for every note, then `write_concept` for each (`6c3f50b:learning_curve/notes.py:L48-75`); `adr.write_adr` for a decision | same |
| Report | Paths on stdout, or `{"errors": [...]}` and exit 1 | same |
| After | `course done <id>` drains the queue | none |

The two paths meet at Validate. Everything after it is shared: the same models, the same pre-flight, the same writer. The model is a writer of outside data, like a client posting a request body: `models.py` calls its models "the trust boundary before anything is written" (`6c3f50b:learning_curve/models.py:L1`).

### Traced flow: one session, end to end

1. **Enter** ([Hooks](../building-claude-code-plugins/hooks.md)). The session ends; the hook pipes its payload to `course session-end`. `session_end` returns unless `cwd` has `.course/` (`6c3f50b:learning_curve/course.py:L202-204`), copies the transcript, and appends one queue line (`6c3f50b:learning_curve/course.py:L206-214`). Every failure is caught, logged to stderr and swallowed, and the command returns 0: fail open, so a broken hook cannot disturb session exit (`6c3f50b:learning_curve/course.py:L235-244`).
2. **Snapshot, then order** ([Check-then-act races](../safe-file-writes/check-then-act-races.md)). The copy, not the original path, is what later steps read. `/learning-curve` runs `course queue`, which dedupes ids and sorts them by each session's first timestamp (`6c3f50b:learning_curve/course.py:L178-180`).
3. **Citable view** ([Grounding claims in citations](../trusting-llm-output/grounding-claims-in-citations.md)). The skill runs `transcript <file>`. Each entry keeps its raw line number (`6c3f50b:learning_curve/transcript.py:L64`):

   ```
   out.append(f"L{n} {entry['type']}: {_clip(text)}")
   ```

4. **The model proposes** ([Structured output](../trusting-llm-output/structured-output.md); [Rubrics](../evaluating-llm-output/rubrics.md)). The model writes concept JSON with sources such as `<session_id>:L<n>-<m>` and a rubric with reasons first, and stages it.
5. **Validate** ([Validation context](../data-validation-with-pydantic/validation-context.md)). `notes --check --session <id>` builds a context with `markers` and `line_count` and validates the whole list in one call (`6c3f50b:learning_curve/notes.py:L32-36`). `session_markers` digests the transcript again (`6c3f50b:learning_curve/cli.py:L53`): the function that numbered the lines is the one that checks them.
6. **Report, then retry** ([Validate then retry](../trusting-llm-output/validate-then-retry.md)). Errors come back as JSON on stdout with exit 1. The model fixes each one from the digest or drops the note.
7. **Review.** The user confirms, edits or drops notes by category. This is a stage the generic flow lacks: a human between Validate and Plan.
8. **Plan, then store** ([All-or-nothing batches](../safe-file-writes/all-or-nothing-batches.md); [Create-or-fail](../safe-file-writes/create-or-fail.md)). `notes` plans every note, collecting conflicts, then writes each (`6c3f50b:learning_curve/notes.py:L48-75`), opening with `'x'` for a new note or `'w'` for an update (`6c3f50b:learning_curve/concept.py:L134`).
9. **After** ([Append-only logs](../safe-file-writes/append-only-logs.md)). `course done <id>` rewrites the queue without the session (`6c3f50b:learning_curve/course.py:L183-191`).

The code path differs at steps 1 to 3: no hook and no queue. `/code-lessons` requires a clean tree, resolves `HEAD` to a commit, and reads files through `git cat-file blob` ([Citing code at a commit](../trusting-llm-output/citing-code-at-a-commit.md)). From step 5 it is the same path.

### Decisions behind the flow

Each was decided for one path; the other path has a counterpart.

| Stage | Decision | Code path counterpart |
|---|---|---|
| Enter | Capture at the event, process later in one batch ([ADR 0013](../../decisions/0013-queue-sessions-at-session-end-extract-later.md)) | `/code-lessons` runs when the user starts it |
| Snapshot | Copy the transcript instead of storing its path, since transcripts are deleted after 30 days by default ([ADR 0014](../../decisions/0014-copy-the-transcript-instead-of-storing-its-path.md)) | A ref pins a commit, not `HEAD` |
| Citable view | Extract from a digest with stable line positions, not a summary ([ADR 0024](../../decisions/0024-extract-from-the-transcript-digest-not-a-summary.md)) | `code files` numbers lines as in the blob |
| Citable view | Read the whole digest, no retrieval: retrieval-augmented generation (RAG) needs a query, and the important concepts are not known in advance ([ADR 0031](../../decisions/0031-read-the-whole-digest-for-extraction-no-rag-or-embeddings.md)) | The model picks files from the tree, then reads each one whole |
| Validate | The code path joins `notes` by making `--session` optional, not by adding a `--code` flag ([ADR 0091](../../decisions/0091-make-session-optional-instead-of-adding-a-code-flag.md)) | No `--code` flag on `notes` |

The last row is the rule "a second entry point joins the flow" applied: the code path got its own Enter and Snapshot and hands off at Validate.

Notes: [Order queued work by when it happened, not when it was queued](../../concepts/order-queued-work-by-when-it-happened-not-when-it-was-queued.md), [A project opts in by running init; `.course/` ignores its transcripts](../../concepts/a-project-opts-in-by-running-init-course-ignores-its-transcr.md), [Fail loudly on what you write to disk; skip bad input to a throwaway view](../../concepts/reject-what-you-persist-skip-what-you-only-read.md)

## Sources

- [Architecture Patterns with Python, ch. 4 § Putting things in folders to see where it all belongs](https://www.cosmicpython.com/book/chapter_04_service_layer.html#_putting_things_in_folders_to_see_where_it_all_belongs), accessed 2026-12-27
- [Architecture Patterns with Python, ch. 4 § Why is everything called a service?](https://www.cosmicpython.com/book/chapter_04_service_layer.html#why_is_everything_a_service), accessed 2026-12-27
- [The Clean Architecture § What data crosses the boundaries](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html#what-data-crosses-the-boundaries), accessed 2026-12-27
