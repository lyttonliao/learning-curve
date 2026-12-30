# Create-or-fail

## The concept

A program that creates files by name, such as `0042-use-sqlite.md`, must not destroy a file that already has that name. The everyday call, `open(path, "w")`, never refuses: if the name exists, the old content is gone before your first byte is written.

### What opening a file does

`open()` turns a name into an open file: an object your code writes through, backed by a file descriptor, the operating system's handle for that file. Its mode string decides what happens to an existing file at the moment of opening, before any write ([Built-in Functions § open](https://docs.python.org/3.12/library/functions.html#open)):

| Mode | Name absent | Name exists |
|---|---|---|
| `"w"` | create | truncate to 0 bytes |
| `"a"` | create | keep, write at the end |
| `"x"` | create | fail with `FileExistsError` |
| `"r+"` | fail with `FileNotFoundError` | keep, write from the start |

A write to a file goes through four stages, and this section is the first:

1. **Open.** The mode is applied: the file is created, emptied, kept, or the call fails.
2. **Write.** Bytes go into Python's buffer, then to the operating system.
3. **Close.** The buffer is flushed to the operating system; `fsync` pushes it to the device.
4. **Publish.** The name points at the finished file. (Stages 2 to 4 are [Torn writes](torn-writes.md).)

Mode `"x"` is "create-or-fail": the existence check and the creation are one call. The operating system offers it as `open` with the `O_CREAT` and `O_EXCL` flags, and for those POSIX requires that "the check for the existence of the file and the creation of the file if it does not exist shall be atomic" with respect to other callers doing the same ([POSIX open § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/open.html#tag_17_372_03)). Atomic means no other process can act between the two halves: it sees the name either absent or created, never in between.

Creating a file, then trying again with the same name:

```
p = Path("0042-use-sqlite.md")
with p.open("x", encoding="utf-8") as f:
    f.write("first\n")
with p.open("x", encoding="utf-8") as f:   # second attempt
    f.write("second\n")
```

```
FileExistsError(17, 'File exists')
first
```

The second `open` raised before anything was written, and the file still reads `first`. With `"w"` in both places, the same code succeeds twice and the file reads `second`.

**What `exists()` then `"w"` does not do.** The usual hand-written guard is `if not p.exists(): p.write_text(...)`. It is two calls, and another process can create the file between them. Two processes, A then B, each running the guard with a 0.2-second pause between check and write:

```
A wrote
B wrote
written by B
```

Both saw the name absent; B's `"w"` then erased A's file. The same two processes using `p.open("x")`:

```
A wrote
B FileExistsError
written by A
```

### Rules

**The mode acts at open, not at write.** `"w"` empties the file when it opens, so a failure before the first write still loses the old content:

```
with p.open("w", encoding="utf-8") as f:
    raise RuntimeError("render failed")
```

leaves `p` at 0 bytes. Render the text first, then open. Replacing an existing file safely is [Torn writes](torn-writes.md).

**Only `"x"` refuses an existing name.** `"w"`, `"a"` and `"r+"` all open an existing file without complaint. Choose the mode from what the name must mean: `"x"` for "this is new", `"w"` only where overwriting is the intent.

**`FileExistsError` is the answer, not a crash.** It is a subclass of `OSError`, so a handler for `OSError` catches it too. Decide what it means for the caller: stop and report the clash, or pick another name and try `"x"` again. Retrying with the same name fails the same way.

**`"x"` protects the name, not what you computed it from.** If the name comes from the directory's contents (the next free number), two writers can compute the same number for different names, and both succeed. That is a check-then-act race; see [Check-then-act races](check-then-act-races.md).

## In this repo

The two commands that create Markdown files a user keeps, `adr` and `notes`, open a new file with `"x"`, so neither can overwrite a committed ADR or note. An update to a note is the one place a file is opened with `"w"`.

### Map

| Writer | Mode | Code |
|---|---|---|
| `adr.write_adr` | `"x"` always | `6c3f50b:learning_curve/adr.py:L88-89` |
| `concept.write_concept` | `"x"` for a new note, `"w"` for an update | `6c3f50b:learning_curve/concept.py:L134` |
| `adr.main` | Reports the refusal as an `io_error` | `6c3f50b:learning_curve/adr.py:L110-113` |

### Traced flow: `adr` writes ADR 0098

1. **Name.** `write_adr` picks the number and the path (`6c3f50b:learning_curve/adr.py:L84-85`).
2. **Open.** It creates and writes the file in one `with` block (`6c3f50b:learning_curve/adr.py:L88-89`):

   ```
   with path.open("x", encoding="utf-8") as f:  # "x": create-or-fail in one step, no race
       f.write(render(decision, number))
   ```

3. **Refuse.** If a file with that exact name exists, `FileExistsError` reaches `main`, which catches every `OSError` and prints it as an `io_error` with exit 1 (`6c3f50b:learning_curve/adr.py:L110-113`). Nothing is overwritten. A test forces the collision by patching `next_number` to return 1, then checks the first file is unchanged (`6c3f50b:tests/test_adr.py:L84-91`).

A note update opens with `"w"`, because a concept with `updates` rewrites its note (`6c3f50b:learning_curve/concept.py:L127-134`):

```
with path.open("x" if concept.updates is None else "w", encoding="utf-8") as f:
```

The mode states the intent: a new concept's file must not exist yet; an update's file must, which `plan_concept` checks by reading it first (`6c3f50b:learning_curve/concept.py:L99-100`). `plan_concept` also checks `path.exists()` for a new concept (`6c3f50b:learning_curve/concept.py:L96-97`), but `"x"` stays on the write: the check runs before the write and can go stale. See [All-or-nothing batches](all-or-nothing-batches.md).

Notes: [Exclusive-create mode closes the check-then-write race](../../concepts/exclusive-create-mode-closes-the-check-then-write-race.md), [Next ADR number is highest + 1, not count + 1](../../concepts/next-adr-number-is-highest-1-not-count-1.md), [Idempotent setup with `exist_ok=True`](../../concepts/idempotent-setup-with-exist-ok-true.md)

## Footnotes

- `render(...)` runs inside the `with` block (`6c3f50b:learning_curve/adr.py:L89`). It cannot fail on a validated `Decision`, and under `"x"` a failure would leave a new, empty file rather than an erased old one.
- Both writers create the directory first with `mkdir(parents=True, exist_ok=True)`, which is safe to repeat (`6c3f50b:learning_curve/adr.py:L83`, `6c3f50b:learning_curve/concept.py:L133`).
- With `O_EXCL`, POSIX also makes `open()` fail on a symbolic link at the path, "regardless of the contents of the symbolic link", so `"x"` cannot be tricked into writing through a planted link ([POSIX open § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/open.html#tag_17_372_03)).

## Sources

- [Built-in Functions § open](https://docs.python.org/3.12/library/functions.html#open), accessed 2026-12-27
- [POSIX open § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/open.html#tag_17_372_03), accessed 2026-12-27
