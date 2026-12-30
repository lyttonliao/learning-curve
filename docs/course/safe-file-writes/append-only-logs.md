# Append-only logs

## The concept

Many files collect records over time: a log, a job queue, an event history. When more than one process adds to the same file, the obvious way to store it, one JSON document that each writer reads, changes and writes back, loses records.

### What an append-only log is

An append-only log is a file that only ever grows at the end, one record per line. Its life has four stages:

1. **Open for append.** `open(path, "a")` creates the file if needed and writes at its end; on some Unix systems, every write goes to the end "regardless of the current seek position" ([Built-in Functions § open](https://docs.python.org/3.12/library/functions.html#open)). The operating system's form of this is the `O_APPEND` flag: "the file offset shall be set to the end of the file prior to each write and no intervening file modification operation shall occur between changing the file offset and the write operation" ([POSIX write § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/write.html#tag_17_699_03)). Each write lands after everything already there, including what other processes wrote a moment ago.
2. **Append one record.** Write a whole line, terminated by `"\n"`. The usual format is JSON Lines: UTF-8, each line one valid JSON value, lines separated by `\n` ([JSON Lines § Each line is a valid JSON value](https://jsonlines.org/#each-line-is-a-valid-json-value)).
3. **Read line by line.** A reader parses each line on its own, so one bad line does not make the rest unreadable.
4. **Compact.** Removing records means writing a new file without them: a whole-file rewrite, with the risks of [Torn writes](torn-writes.md).

There is no read before the write, so there is nothing to go stale: a writer does not need to know what the file holds to add to it.

Two processes, each appending 500 records with `open("a")`, one record per open:

```
for i in range(500):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"who": who, "i": i}) + "\n")
```

```
jsonl: 1000 lines, 1000 parse
```

Every record is there and every line parses. The log fails when a write stops partway. If a process dies mid-append, the last line has no `"\n"`, and the next writer's record is glued onto it:

```
'{"id": "b", "end{"id": "c"}'
```

That one line is neither `b` nor `c`; a reader that skips it has lost two records, not one.

**What a JSON array does not do.** The same two processes, each running `items = json.loads(p.read_text()); items.append(...); p.write_text(json.dumps(items))` 500 times:

```
array: 501 items
```

and one of the two processes crashed with `JSONDecodeError: Expecting value: line 1 column 1 (char 0)`, because it read the file while the other's `write_text` had just emptied it. Each writer read the array, the other wrote, and the first then wrote back its stale copy over the other's record. This read-modify-write pattern is safe only with one writer, or with a lock (see [Check-then-act races](check-then-act-races.md)).

### Rules

**Start on a fresh line after a torn tail.** Before appending, check whether the file is non-empty and does not end in `"\n"`; if so, write a `"\n"` first. The torn record is still lost, but the new one gets its own line:

```
torn = log.stat().st_size > 0 and not log.read_bytes().endswith(b"\n")
with log.open("a") as f:
    f.write(("\n" if torn else "") + json.dumps({"id": "c"}) + "\n")
```

The example above then reads `['a', 'c']` instead of `['a']`.

**Write a record as one complete line, in one write.** POSIX's promise holds per `write()` call. Build the whole line first and write it at once; a record written in pieces (the JSON, then a separate `"\n"`) gives another appender a gap to land in.

**Skip a line that does not parse, rather than fail the read.** One torn line should cost one record, not the whole log. Skipping hides the loss, so log or count skipped lines where losing a record matters.

**Appends are safe on a local disk, not on NFS.** Linux warns that `O_APPEND` "may lead to corrupted files on NFS filesystems if more than one process appends data to a file at once", because NFS has no append and the client simulates it ([open(2) § Description](https://man7.org/linux/man-pages/man2/open.2.html#DESCRIPTION)). On a network filesystem, use a lock or a database.

**Removal is a rewrite.** An append-only log suits data that is mostly added. Draining or compacting it is the one step that rewrites the file, so it needs the write-aside recipe from [Torn writes](torn-writes.md), and it must not run while writers append, or their new lines are lost with the old file.

## In this repo

The repo keeps two logs, both written by the `SessionEnd` hook, which can run twice at once: the session queue, `.course/staged/queue.jsonl`, and the hook log, `~/.learning-curve/hook.log`. Both only ever append; only `course done` rewrites the queue.

### Map

| Piece | Code | Job |
|---|---|---|
| Hook command | `6c3f50b:hooks/hooks.json:L8` | Runs `course session-end`; appends `started` and `finished` lines to the hook log with `>>` |
| Writer | `session_end` (`6c3f50b:learning_curve/course.py:L194-214`) | Appends one queue line per session, after a torn-tail check |
| Reader | `_read_queue` (`6c3f50b:learning_curve/course.py:L127-145`) | Parses line by line, skips a line that is not JSON |
| Compact | `done` (`6c3f50b:learning_curve/course.py:L183-191`) | Rewrites the queue without the finished ids |

### Traced flow: a session ends and is queued

1. **Entry.** Claude Code runs the hook command when a session ends (`6c3f50b:hooks/hooks.json:L8`). It calls `course session-end`, which passes the hook's JSON to `session_end`. The function first copies the transcript (`6c3f50b:learning_curve/course.py:L206`).

2. **Open for append, after a torn-tail check.** `session_end` builds the entry, checks the last byte, and appends one line (`6c3f50b:learning_curve/course.py:L210-214`):

   ```
   entry = {"session_id": session_id, "ended_at": dt.datetime.now(dt.UTC).isoformat()}
   # Start a fresh line after a torn append, or this entry would be corrupted too.
   torn = queue.is_file() and queue.stat().st_size > 0 and not queue.read_bytes().endswith(b"\n")
   with queue.open("a", encoding="utf-8") as f:
       f.write(("\n" if torn else "") + json.dumps(entry) + "\n")
   ```

   The whole line, leading `"\n"` included, is one `f.write`. A torn tail is a real risk here: the hook has a 1.5-second budget, and a run past it is cancelled ([ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md)).

   Decision: **JSONL for the session queue** ([ADR 0016](../../decisions/0016-jsonl-for-the-session-queue.md)). A JSON array means a read-modify-write per session; appended lines "cannot corrupt each other when two sessions end at once". Draining (`done`) still rewrites the file.

3. **Read line by line.** `course queue` and `course done` read through `_read_queue`, which skips a line that is not JSON (`6c3f50b:learning_curve/course.py:L139-144`):

   ```
   try:
       entries.append(json.loads(line))
   except json.JSONDecodeError:
       # shortcut: that session stays unqueued, though its transcript is on disk;
       # upgrade to logging the line if sessions go missing.
       continue
   ```

   A test writes half an entry, queues another session, and checks both good sessions are listed (`6c3f50b:tests/test_course.py:L134-141`).

4. **Compact.** `course done` rewrites the queue in place; see [Torn writes](torn-writes.md) for why that is a named shortcut.

Notes: [Append-only JSONL adds a record without rewriting the file](../../concepts/append-only-jsonl-adds-a-record-without-rewriting-the-file.md), [An append after a torn line corrupts the next record too](../../concepts/an-append-after-a-torn-line-corrupts-the-next-record-too.md), [Append only what is missing, and a rerun changes nothing](../../concepts/append-only-what-is-missing-and-a-rerun-changes-nothing.md)

## Footnotes

- The torn check reads the whole queue with `read_bytes()` to test one byte. The queue holds one short line per pending session, so this stays cheap.
- Before the append, `session_end` skips a session already queued (`6c3f50b:learning_curve/course.py:L208-209`); that check and the append are two steps, covered in [Check-then-act races](check-then-act-races.md).
- The hook log tags each line with the shell's process id, `[$$]`, so the lines of two concurrent runs can be told apart, and a `started` with no `finished` marks a killed run (`6c3f50b:hooks/hooks.json:L8`, [ADR 0019](../../decisions/0019-start-and-finish-markers-in-the-hook-log-skip-rotation-and-a.md)).

## Sources

- [Built-in Functions § open](https://docs.python.org/3.12/library/functions.html#open), accessed 2026-12-27
- [POSIX write § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/write.html#tag_17_699_03), accessed 2026-12-27
- [JSON Lines § Each line is a valid JSON value](https://jsonlines.org/#each-line-is-a-valid-json-value), accessed 2026-12-27
- [open(2) § Description](https://man7.org/linux/man-pages/man2/open.2.html#DESCRIPTION), accessed 2026-12-27
