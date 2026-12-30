# Actionable errors

## The concept

A command failed. Its caller, a person or a model, has only the message to go on. If the message does not say what to change, the next step is reading the code.

### What makes an error actionable

An error is *actionable* when the caller can fix the problem from the message alone. Getting there is a job for the layers an error passes through, in four stages:

1. **Raise.** The code that fails raises with what it knows: `json.loads` knows the line and column, not which file it was reading or why.
2. **Propagate.** The exception passes up through each caller until one catches it.
3. **Translate.** The layer that knows the caller's terms (which file, which command, what a valid value looks like) catches the errors it expects and rewrites them: what failed, on which input, and what to do ([Command Line Interface Guidelines § Errors](https://clig.dev/#errors)).
4. **Report.** The top layer prints the message to the reader's stream and ends with a nonzero status ([Exit codes](exit-codes.md)).

A program that reads a port from a JSON config, with no translate stage, given a file whose key is misspelled:

```
$ python raw.py typo.json
...
KeyError: 'port'
```

The message is accurate and useless: it names neither the file nor the fix. The same program with a translate stage in `main`:

```
try:
    port = load_port(path)
except (OSError, json.JSONDecodeError, KeyError) as e:
    print(f"{path}: no valid port ({type(e).__name__}: {e}); "
          f'expected {{"port": 8080}}', file=sys.stderr)
    return 1
```

```
$ python app.py good.json
8080
$ python app.py typo.json; echo "exit $?"
typo.json: no valid port (KeyError: 'port'); expected {"port": 8080}
exit 1
```

`load_port` stayed simple and raised what it knew; `main`, which knows the path and the expected shape, added both. The original error stays in the message, so nothing is lost.

**What a traceback does not do.** A traceback answers "where in the code did it fail", for the person who will change the code. An actionable message answers "what do I change", for the person who ran the command. Both have a place: an expected failure gets a rewritten message, and an unexpected one keeps its traceback, because only a developer can fix it ([Command Line Interface Guidelines § Errors](https://clig.dev/#errors)).

### Rules

**Catch the errors you expect, by type, at the layer that knows the input.** "If you're expecting an error to happen, catch it and rewrite the error message to be useful" ([Command Line Interface Guidelines § Errors](https://clig.dev/#errors)). Name the types: `except Exception` would turn a bug in your own code into a message that blames the config.

**Raise where nothing else would: an input that matches nothing.** No low-level error fires for a name that is well-formed but unknown, so the program has to check it. A picker that stored `fixturs` would exit 0 and pick nothing; one that compares the names with what exists says so:

```
$ python pick.py fixturs; echo "exit $?"
no note named fixturs; known: fixtures, markers
exit 1
```

Ignoring an unknown name is safe only when the result is the same either way, as when removing something that is not there.

**When inputs are independent, collect every error before failing.** Raising at the first problem, *fail-fast*, shows one error per run, so the caller fixes and reruns once per error. A checker that loops over files, records each file's error and moves on, reports all of them in one run:

```
$ python lint.py a.json b.json missing.json good.json; echo "exit $?"
a.json: Expecting property name enclosed in double quotes: line 2 column 1 (char 2)
b.json: Illegal trailing comma before end of array: line 1 column 3 (char 2)
missing.json: [Errno 2] No such file or directory: 'missing.json'
exit 1
```

Fail fast instead when a later step needs the earlier one to succeed.

**Group similar errors and keep them short.** "Signal-to-noise ratio is crucial": the more irrelevant output, the longer the fix takes, and many errors of one kind read better under one header ([Command Line Interface Guidelines § Errors](https://clig.dev/#errors)). For a program reading the errors, the same rule means one structured list, each entry naming its input.

## In this repo

Every command reports errors in one shape for its reader, a skill: a JSON list on stdout, each entry with a `type`, a `loc` naming the input and a `msg`, printed by `fail` (`6c3f50b:learning_curve/errors.py:L10-13`). The shape is Pydantic's error list, so a validation error and a file error read the same way.

### Map

| Piece | Stage | Job |
|---|---|---|
| `outline` | Translate | Rewrites a malformed `config.json` into one error naming the file and `course init` (`6c3f50b:learning_curve/course.py:L70-80`) |
| `_picks` | Translate | Says a malformed `selection.json` can be fixed, or deleted to drop every pick (`6c3f50b:learning_curve/course.py:L45-56`) |
| `pick` | Raise | Rejects a slug that names no note (`6c3f50b:learning_curve/course.py:L93-102`) |
| `check_refs` | Report | Collects every file's bad refs before failing (`6c3f50b:learning_curve/code.py:L203-215`) |
| `fail` | Report | Prints every error as one JSON list and returns 1 (`6c3f50b:learning_curve/errors.py:L10-13`) |

### Traced flow: `course list` with a broken config

1. **Raise.** `main` parses `list` and `run` calls `outline` (`6c3f50b:learning_curve/course.py:L260-262`). `outline` reads `config.json`, and `json.loads` raises `JSONDecodeError` on `{` (`6c3f50b:learning_curve/course.py:L75`).
2. **Propagate.** The error rises one frame, to `outline`'s own `except (ValueError, KeyError, TypeError)`, which sets `user = -1` (`6c3f50b:learning_curve/course.py:L74-77`).
3. **Translate.** `-1` is not a valid level, so `outline` raises `ValueError` with the path and the command that rewrites the file (`6c3f50b:learning_curve/course.py:L79-80`).
4. **Report.** `main` catches the `ValueError` and passes it to `fail` as a `value_error`, which prints it and returns 1 (`6c3f50b:learning_curve/course.py:L249-250`):

   ```
   $ python -m learning_curve.course list
         "msg": "/…/ae/.course/config.json has no valid level; run `course init --level beginner|mid|senior|staff`"
   ```

The tests pin the message, not only the exception type: each malformed config, from `{` to `{"level": 1.0}`, must raise a `ValueError` that matches `init --level` (`6c3f50b:tests/test_course.py:L222-230`).

The other two rules, in the repo's own commands: `course check typo` fails with `"msg": "no note named typo"` and exits 1, while `course done` with an unknown session id removes nothing and leaves the queue as the caller wanted (`6c3f50b:learning_curve/course.py:L183-188`). `code refs notes.md two.md missing.md`, given a folder, a binary file and a missing file, reports all three: `check_refs` appends each file's error and `continue`s (`6c3f50b:learning_curve/code.py:L207-211`).

Notes: [A config error should name the file and the command that fixes it](../../concepts/a-config-error-should-name-the-file-and-the-command-that-fix.md), [Collect every input's errors before failing, so one bad file hides nothing](../../concepts/collect-every-input-s-errors-before-failing-so-one-bad-file.md), [Reject a name that matches nothing, or the command silently does nothing](../../concepts/reject-a-name-that-matches-nothing-or-the-command-silently-d.md), [Decoding text is a separate failure from I/O](../../concepts/decoding-text-is-a-separate-failure-from-i-o.md), [`raise X from e` marks a deliberate translation](../../concepts/raise-x-from-e-marks-a-deliberate-translation.md)

## Footnotes

- A decode failure is not an I/O failure. `UnicodeDecodeError` is a `ValueError`, not an `OSError`, so `check_refs` catches `(OSError, UnicodeDecodeError)` to report a binary file instead of crashing (`6c3f50b:learning_curve/code.py:L209`).

## Sources

- [Command Line Interface Guidelines § Errors](https://clig.dev/#errors), accessed 2026-12-27
