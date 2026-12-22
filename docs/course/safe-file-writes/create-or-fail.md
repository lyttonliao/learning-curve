# Create-or-fail

## The concept

Opening a file for writing with `'w'` truncates it if it exists. To create a file only if it does not exist, Python's `open()` has mode `'x'`: "open for exclusive creation, failing if the file already exists" ([Built-in Functions § open](https://docs.python.org/3.12/library/functions.html#open)). It raises `FileExistsError` instead of overwriting.

The point is that the check and the create are one operation. The alternative, `if not path.exists(): open(path, 'w')`, checks first and creates second; another writer can create the file in between, and `'w'` then overwrites it. POSIX defines the same guarantee at the system-call level: with `O_CREAT` and `O_EXCL` set, "the check for the existence of the file and the creation of the file if it does not exist shall be atomic with respect to other threads executing open() naming the same filename in the same directory with O_EXCL and O_CREAT set" ([POSIX open § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/open.html#tag_17_372_03)).

Example: two runs write `0042-use-sqlite.md` at once. With `'w'`, the second silently replaces the first. With `'x'`, the second raises `FileExistsError`, and the first file is untouched.

## In this repo

### Map

| Writer | Mode | Code |
|---|---|---|
| `adr.write_adr` | `'x'` always | `15a4854:learning_curve/adr.py:L87` |
| `concept.write_concept` | `'x'` for a new note, `'w'` for an update | `15a4854:learning_curve/concept.py:L116` |

### Traced flow: `adr` writes ADR 0098

1. `write_adr` picks the number and the path (`15a4854:learning_curve/adr.py:L83-84`).
2. It creates the file in one step (`15a4854:learning_curve/adr.py:L87-88`):

   ```
   with path.open("x", encoding="utf-8") as f:  # "x": create-or-fail in one step, no race
       f.write(render(decision, number))
   ```

3. If a file with that exact name exists, `FileExistsError` (an `OSError`) is caught in `main` and printed as an `io_error` (`15a4854:learning_curve/adr.py:L109-112`). Nothing is overwritten.

A note update opens with `'w'`, because "a concept with `updates` rewrites the note" (`15a4854:learning_curve/concept.py:L110-111`, mode at `15a4854:learning_curve/concept.py:L116`):

```
with path.open("x" if concept.updates is None else "w", encoding="utf-8") as f:
```

The mode states the intent: a new concept must not exist yet; an update must already exist, which `plan_concept` checks by reading it (`15a4854:learning_curve/concept.py:L81-82`).

## Footnotes

- `'x'` protects the file, not the number: two writers with different titles get different paths and can both claim 0098. See [Check-then-act races](check-then-act-races.md).

## Sources

- [Built-in Functions § open](https://docs.python.org/3.12/library/functions.html#open), accessed 2026-12-18
- [POSIX open § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/open.html#tag_17_372_03), accessed 2026-12-18
