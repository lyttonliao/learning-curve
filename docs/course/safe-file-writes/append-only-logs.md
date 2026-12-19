# Append-only logs

## The concept

A file that collects records over time can be stored two ways: one document (a JSON array) that is read, changed and rewritten on every update, or a log that only ever gets new lines at the end.

Read-modify-write loses updates under concurrency: two writers read the same array, each adds its record, each writes, and the second write erases the first record. Appending avoids the read. POSIX defines it for the `O_APPEND` flag: "the file offset shall be set to the end of the file prior to each write and no intervening file modification operation shall occur between changing the file offset and the write operation" ([POSIX write § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/write.html#tag_17_699_03)). Two appenders cannot overwrite each other's bytes. POSIX does not promise that their writes never interleave; short lines, each written in one call, are what keep them intact in practice.

JSON Lines is the usual format for such a log: UTF-8, each line one valid JSON value, lines separated by `\n` ([JSON Lines § Each line is a valid JSON value](https://jsonlines.org/#each-line-is-a-valid-json-value)). A reader parses line by line, so one bad line does not make the rest unreadable.

The cost: removing records still means a rewrite, so an append-only log suits data that is mostly added to.

## In this repo

### Map

| Log | Writer | Code |
|---|---|---|
| `.course/staged/queue.jsonl` | `session_end` appends one entry per session | `15a4854:learning_curve/course.py:L195-199` |
| `~/.learning-curve/hook.log` | The hook shell appends with `>>` | `15a4854:hooks/hooks.json:L8` |

### Traced flow: two sessions end in the same second

1. Each hook runs `session_end`, which appends one line (`15a4854:learning_curve/course.py:L195-199`):

   ```
   entry = {"session_id": session_id, "ended_at": dt.datetime.now(dt.UTC).isoformat()}
   ...
   with queue.open("a", encoding="utf-8") as f:
       f.write(("\n" if torn else "") + json.dumps(entry) + "\n")
   ```

2. Both lines land at the end of the file, in some order. Neither erases the other.

3. Readers parse line by line and skip a line that is not valid JSON (`15a4854:learning_curve/course.py:L120-129`).

Decision: **JSONL for the session queue** ([ADR 0016](../../decisions/0016-jsonl-for-the-session-queue.md)). A JSON array means a read-modify-write per session. Appended lines cannot corrupt each other when two sessions end at once. Draining (`done`) still rewrites the file.

That rewrite is not protected (`15a4854:learning_curve/course.py:L174-176`):

```
# shortcut: not atomic, so a crash mid-write loses the queue; acceptable while transcripts
# stay on disk, upgrade to write-temp-then-rename if that changes.
queue.write_text("".join(json.dumps(e) + "\n" for e in keep), encoding="utf-8")
```

The named upgrade is the `os.replace` technique from [All-or-nothing batches](all-or-nothing-batches.md).

## Footnotes

- The hook log uses the same idea from the shell: `>>` appends, and `[$$]` tags each line with the shell's process id (`15a4854:hooks/hooks.json:L8`), so the lines of two concurrent runs can be told apart.

## Sources

- [POSIX write § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/write.html#tag_17_699_03), accessed 2026-12-18
- [JSON Lines § Each line is a valid JSON value](https://jsonlines.org/#each-line-is-a-valid-json-value), accessed 2026-12-18
