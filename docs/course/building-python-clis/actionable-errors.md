# Actionable errors

## The concept

A command failed. The caller, a person or a model, has only the message to go on. If it does not say what to change, the next step is reading the code.

An error starts deep in the code and passes up through each caller on its way out. The code that fails knows what broke but not why it was asked; the code at the top knows the user's terms (which file, which command) but not what broke. Left alone, the low-level message reaches the user unchanged. Parse a broken `config.json` with nothing catching the error:

```
$ echo '{' > c.json
$ python -c 'import json; json.loads(open("c.json").read())["level"]'
json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 2 column 1 (char 2)
```

The message is accurate and useless: it names neither the file nor the fix. An error is *actionable* when the caller can fix the problem from the message alone. The rules below are what the layer that knows the user's terms adds on the way up.

**Catch the expected error and rewrite it with the file and the fix.** "If you're expecting an error to happen, catch it and rewrite the error message to be useful" ([Command Line Interface Guidelines § Errors](https://clig.dev/#errors)). `outline` catches a bad config's `JSONDecodeError`, `KeyError` or `TypeError` and raises one `ValueError` with the path and the command that rewrites the file (`6c3f50b:learning_curve/course.py:L71-80`):

```
$ python -m learning_curve.course list
      "msg": "/…/ae/.course/config.json has no valid level; run `course init --level beginner|mid|senior|staff`"
```

**The layer that loops over inputs collects every error before failing.** Raising at the first problem, *fail-fast*, shows one error per run. Give `code refs` three inputs it cannot read, a folder named `notes.md`, a binary file and a missing one:

```
$ python -m learning_curve.code refs notes.md two.md missing.md
      "msg": "[Errno 21] Is a directory: 'notes.md'"
      "msg": "'utf-8' codec can't decode byte 0xff in position 0: invalid start byte"
      "msg": "[Errno 2] No such file or directory: 'missing.md'"
```

`check_refs` appends each file's errors to one list, `continue`s past an unreadable file, and fails once at the end (`6c3f50b:learning_curve/code.py:L203-215`). Collect when the caller can fix every error in one pass; fail fast when a later step needs the earlier one to succeed.

**Reject an input that matches nothing.** No low-level error fires for a name that is valid but unknown, so only the top layer can catch it. Stored as is, `course check typo` would exit 0 and pick nothing. `pick` compares the slugs with the notes on disk before writing (`6c3f50b:learning_curve/course.py:L93-102`):

```
$ python -m learning_curve.course check typo
      "msg": "no note named typo"
$ echo $?
1
```

Ignoring is safe only when the result is the same either way: `done` with an unknown session id removes nothing, which leaves the queue as the caller wanted (`6c3f50b:learning_curve/course.py:L183-184`).

## In this repo

### Map

| Piece | Job |
|---|---|
| `fail` | Prints every error as one JSON list and returns exit code 1, the shape every command shares (`6c3f50b:learning_curve/errors.py:L10-13`) |
| `outline` | Rewrites a malformed `config.json` into one error naming the file and `course init` (`6c3f50b:learning_curve/course.py:L71-80`) |
| `_picks` | Says a malformed `selection.json` can be fixed or deleted to drop every pick (`6c3f50b:learning_curve/course.py:L46-56`) |
| `check_refs` | Collects every file's bad refs before failing (`6c3f50b:learning_curve/code.py:L203-215`) |
| `pick` | Rejects a slug that names no note (`6c3f50b:learning_curve/course.py:L93-102`) |

### Traced flow: `course list` with a broken config

1. `main` parses `list` and calls `outline` (`6c3f50b:learning_curve/course.py:L217`).
2. `outline` reads `config.json`; `json.loads` raises `JSONDecodeError` on `{`. The `except (ValueError, KeyError, TypeError)` sets `user = -1` (`6c3f50b:learning_curve/course.py:L74-77`).
3. `-1` is not a valid level, so `outline` raises `ValueError` with the path and the `course init` command (`6c3f50b:learning_curve/course.py:L79-80`).
4. `main` catches the `ValueError` and passes it to `fail` as a `value_error` (`6c3f50b:learning_curve/course.py:L249-250`).
5. `fail` prints the JSON and `main` returns 1 (`6c3f50b:learning_curve/errors.py:L10-13`).

The tests pin the message, not only the exception type: each malformed config, from `{` to `{"level": 1.0}`, must raise a `ValueError` that matches `init --level` (`6c3f50b:tests/test_course.py:L220-229`).

## Footnotes

- A decode failure is not an I/O failure. `UnicodeDecodeError` is a `ValueError`, not an `OSError`, so `check_refs` catches `(OSError, UnicodeDecodeError)` to report `two.md` above instead of crashing (`6c3f50b:learning_curve/code.py:L209`).

## Sources

- [Command Line Interface Guidelines § Errors](https://clig.dev/#errors), accessed 2026-12-24
