# Torn writes

## The concept

A torn write is a write that stopped partway: the process was killed, the disk filled, or the OS wrote fewer bytes than asked. POSIX allows the short case explicitly: if a write asks for more bytes than there is room for, "only as many bytes as there is room for shall be written" ([POSIX write § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/write.html#tag_17_699_03)). For a line-based log the result is a last line with no newline, often invalid JSON.

A torn line does two kinds of damage. The torn record itself is lost. And the next append starts on the same line, so the next, valid record is glued to the torn one and lost too, unless the writer notices.

Defenses, from cheap to costly:

- **Readers skip bad lines**, so one torn record does not block the file.
- **Writers start on a fresh line** if the file does not end in a newline, so the damage stays one record.
- **Write aside, then rename** with `os.replace`, so a whole file is never half-written ([os § os.replace](https://docs.python.org/3.12/library/os.html#os.replace)).

## In this repo

### Map

| Defense | Code |
|---|---|
| Reader skips a line that is not JSON | `_read_queue` (`15a4854:learning_curve/course.py:L112-130`) |
| Writer starts a fresh line after a torn one | `session_end` (`15a4854:learning_curve/course.py:L196-199`) |
| Hook kill shows in the log | `started` with no `finished` (`15a4854:hooks/hooks.json:L8`) |

### Traced flow: the hook is killed mid-append

1. A session's hook is cancelled at the 1.5-second `SessionEnd` budget ([ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md)) while appending. The queue ends with `{"session_id": "s1", "ended_a`, no newline.

2. The next session's `session_end` checks the last byte before appending (`15a4854:learning_curve/course.py:L196-199`):

   ```
   # Start a fresh line after a torn append, or this entry would be corrupted too.
   torn = queue.is_file() and queue.stat().st_size > 0 and not queue.read_bytes().endswith(b"\n")
   with queue.open("a", encoding="utf-8") as f:
       f.write(("\n" if torn else "") + json.dumps(entry) + "\n")
   ```

   Its entry gets its own line.

3. `_read_queue` skips the torn line (`15a4854:learning_curve/course.py:L124-129`):

   ```
   try:
       entries.append(json.loads(line))
   except json.JSONDecodeError:
       # shortcut: that session stays unqueued, though its transcript is on disk;
       # upgrade to logging the line if sessions go missing.
       continue
   ```

   `s1` is not queued. Its transcript was copied before the append (`15a4854:learning_curve/course.py:L191`), so it can still be queued by appending its line to `queue.jsonl` by hand.

4. The hook log shows the kill: a `started` line with no `finished` line.

## Footnotes

- `read_bytes()` reads the whole queue to check one byte. The queue is one short line per session, so this stays cheap.

## Sources

- [POSIX write § Description](https://pubs.opengroup.org/onlinepubs/9799919799/functions/write.html#tag_17_699_03), accessed 2026-12-18
- [os § os.replace](https://docs.python.org/3.12/library/os.html#os.replace), accessed 2026-12-18
