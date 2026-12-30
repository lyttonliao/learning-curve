# Torn writes

## The concept

A program that rewrites a whole file, such as a config, a state file or a queue, can be stopped partway: killed, out of disk, or the machine loses power. A reader then finds half of the new content, or none, and the old content is gone too.

### What happens between `write` and the disk

A torn write is a file left holding only part of what a write meant to put there. It happens because the bytes of one write pass through three places, and a failure can stop them at any of them:

1. **Python's buffer**, inside your process. `f.write(text)` usually just copies `text` there. The buffer goes to the operating system when it fills, on `flush()`, or on close ([io § BufferedWriter](https://docs.python.org/3.12/library/io.html#io.BufferedWriter)). It dies with the process.
2. **The operating system's cache**, in memory the kernel owns. Once there, the bytes survive your process dying, and other processes reading the file see them. They do not survive a crash of the machine: "a successful return from write() does not make any guarantee that data has been committed to disk" ([write(2) § Notes](https://man7.org/linux/man-pages/man2/write.2.html#NOTES)).
3. **The device.** `os.fsync(fd)` asks the kernel to transfer the file's cached data to storage and returns when the device reports it done ([fsync(2) § Description](https://man7.org/linux/man-pages/man2/fsync.2.html#DESCRIPTION)). From Python: `f.flush()`, then `os.fsync(f.fileno())` ([os § os.fsync](https://docs.python.org/3.12/library/os.html#os.fsync)).

Writing in place, with `"w"`, also empties the file at open (see [Create-or-fail](create-or-fail.md)), so from the moment of opening until the last byte reaches the device, a failure leaves a torn file.

The fix is to never write the file that readers use. **Write aside, then rename**: write the new content to a temporary file in the same directory, flush and `fsync` it, then `os.replace(tmp, path)`. A rename changes which file a name points to, and POSIX requires that a name being replaced "shall remain visible to other threads throughout the renaming operation and refer either to the file referred to by new or old before the operation began" ([POSIX rename § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/rename.html#tag_17_489_03)). Python's `os.replace` is that rename, and it is atomic when it succeeds ([os § os.replace](https://docs.python.org/3.12/library/os.html#os.replace)). The four write stages from [Create-or-fail](create-or-fail.md) then fall on two files: open, write and close on the temporary one, publish on the real name.

A settings file holds `{"theme": "dark", ...}` (48 bytes). A process starts to replace it with 25,921 bytes of new JSON, flushes the first 5,000 and dies (`os._exit(1)`). Written in place with `open("w")`:

```
5000 bytes
JSONDecodeError: Expecting value: line 1 column 5001 (char 5000)
```

The same crash, writing to `tempfile.NamedTemporaryFile(dir=p.parent, delete=False)` instead:

```
48 bytes
valid: dark 3 plugins
```

The old file is untouched; the half-written new one is a stray `.settings.aepl04vo` beside it. Without the crash, the write-aside version finishes with `os.replace` and readers see the new file whole:

```
25921 bytes
valid: light 3000 plugins
```

**What `Path.write_text` does not do.** `write_text` opens the file, writes, and closes it, overwriting an existing file ([pathlib § Path.write_text](https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.write_text)). It is the in-place case above: no temporary file, no `fsync`, no rename. It suits a file nobody else reads and you can recreate.

### Rules

**Unflushed bytes die with the process.** Opening with `"w"`, writing 100 bytes and calling `os._exit(1)` before the `with` block ends leaves a 0-byte file: the bytes were still in Python's buffer. An ordinary exception does run `close()`, which flushes ([io § IOBase.close](https://docs.python.org/3.12/library/io.html#io.IOBase.close)); a kill or a hard exit does not.

**Closed is not durable.** After `close()`, the bytes are in the operating system's cache, safe from your process but not from a power cut. Call `f.flush()` then `os.fsync(f.fileno())` before you depend on the content surviving the machine, as the write-aside recipe does before its rename.

**Readers see the old file or the new one, never a mix.** The temporary file is invisible under the real name until `os.replace` runs, and the rename swaps the name in one step. The whole recipe:

```
def replace_file(path: Path, text: str) -> None:
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", delete=False
    ) as f:
        try:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            os.unlink(f.name)
            raise
    os.replace(f.name, path)
```

**Put the temporary file next to the target.** `os.replace` "may fail if src and dst are on different filesystems" ([os § os.replace](https://docs.python.org/3.12/library/os.html#os.replace)), and the system temp directory can be one. `dir=path.parent` keeps both names on one filesystem. A temp file left by a kill, like `.settings.aepl04vo` above, is harmless to readers; delete strays on the next run if they pile up.

**The new file keeps the temporary file's permissions, so copy the old mode.** The rename moves the temporary file into place, mode and all, and `tempfile` creates it "readable and writable only by the creating user ID" ([tempfile § mkstemp](https://docs.python.org/3.12/library/tempfile.html#tempfile.mkstemp)). Replacing a `0644` file with the recipe above leaves it `0600`, so a service that read it as another user now gets "Permission denied". Read the old mode first and set it on the temporary file before the rename:

```
mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o644
...
os.chmod(f.name, mode)  # inside the try, after fsync
```

Run against a `0644` file, the recipe without `chmod` left it `0o600`; with it, the file stayed `0o644`.

## In this repo

The repo has no write-aside helper: every whole-file rewrite is in place. The one that matters is `course done`, which rewrites the session queue, and its code says so in a `shortcut:` comment; the risk is also listed under Known issues (`6c3f50b:README.md:L62`).

### Map

| Rewrite | Code | Lost if torn |
|---|---|---|
| `course done` rewrites `.course/staged/queue.jsonl` | `done` (`6c3f50b:learning_curve/course.py:L183-191`) | The queue; transcripts stay on disk |
| `course check` / `uncheck` rewrite `.course/selection.json` | `pick` (`6c3f50b:learning_curve/course.py:L109`) | The user's note picks |
| `notes` rewrites a note on update | `write_concept` (`6c3f50b:learning_curve/concept.py:L134`) | That note; it is in git |

### Traced flow: `course done s1`

1. **Entry.** The skill runs `course done <session_id>` once a session's writes succeed (`6c3f50b:skills/learning-curve/SKILL.md:L129`), and `main` dispatches it to `done` (`6c3f50b:learning_curve/course.py:L268-269`).
2. **Read.** `done` reads every entry and keeps those not named (`6c3f50b:learning_curve/course.py:L188`).
3. **Open, write, close, in place.** It rewrites the file with `write_text` (`6c3f50b:learning_curve/course.py:L189-191`):

   ```
   # shortcut: not atomic, so a crash mid-write loses the queue; acceptable while transcripts
   # stay on disk, upgrade to write-temp-then-rename if that changes.
   queue.write_text("".join(json.dumps(e) + "\n" for e in keep), encoding="utf-8")
   ```

   `write_text` truncates at open, so a kill before the bytes reach the operating system leaves an empty or partial queue. No `fsync` follows.
4. **No publish step.** There is no temporary file and no rename; the upgrade the comment names is the recipe above. The risk is accepted because each queued session's transcript was already copied to `.course/transcripts/` by the hook (`6c3f50b:learning_curve/course.py:L206`), so a lost queue entry can be appended again from the transcript's id.

Notes: [Rewriting a file in place is not atomic](../../concepts/rewriting-a-file-in-place-is-not-atomic.md), [A copied transcript may end in a half-written line](../../concepts/a-copied-transcript-may-end-in-a-half-written-line.md), [Check one byte at the end, not the whole file](../../concepts/check-one-byte-at-the-end-not-the-whole-file.md)

## Footnotes

- `fsync` on a file "does not necessarily ensure that the entry in the directory containing the file has also reached disk"; for a rename to survive power loss, `fsync` the directory too ([fsync(2) § Description](https://man7.org/linux/man-pages/man2/fsync.2.html#DESCRIPTION)).
- POSIX lets a single `write()` write fewer bytes than asked, for example when the disk fills ([POSIX write § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/write.html#tag_17_699_03)); a torn file can come from a full disk as well as a kill.
- A torn append, the last line of a log cut short, is in [Append-only logs](append-only-logs.md).

## Sources

- [tempfile § mkstemp](https://docs.python.org/3.12/library/tempfile.html#tempfile.mkstemp), accessed 2026-12-27
- [io § BufferedWriter](https://docs.python.org/3.12/library/io.html#io.BufferedWriter), accessed 2026-12-27
- [io § IOBase.close](https://docs.python.org/3.12/library/io.html#io.IOBase.close), accessed 2026-12-27
- [write(2) § Notes](https://man7.org/linux/man-pages/man2/write.2.html#NOTES), accessed 2026-12-27
- [fsync(2) § Description](https://man7.org/linux/man-pages/man2/fsync.2.html#DESCRIPTION), accessed 2026-12-27
- [os § os.fsync](https://docs.python.org/3.12/library/os.html#os.fsync), accessed 2026-12-27
- [POSIX rename § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/rename.html#tag_17_489_03), accessed 2026-12-27
- [os § os.replace](https://docs.python.org/3.12/library/os.html#os.replace), accessed 2026-12-27
- [pathlib § Path.write_text](https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.write_text), accessed 2026-12-27
- [POSIX write § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/write.html#tag_17_699_03), accessed 2026-12-27
