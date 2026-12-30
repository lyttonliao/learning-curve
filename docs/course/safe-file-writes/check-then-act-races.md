# Check-then-act races

## The concept

Code that looks at the file system and then acts on what it saw, such as "if the file is absent, create it" or "if the id is not in the queue, append it", assumes nothing changes in between. Another process can change it, and then both processes act on an answer that is no longer true.

### What a check-then-act race is

A check-then-act race, also called time-of-check to time-of-use (TOCTOU), has three stages:

1. **Check.** Read some state: does the file exist, is the id in the queue, what is the highest number used.
2. **Decide.** Choose an action from the answer.
3. **Act.** Write, based on the answer from stage 1.

The race is the gap between 1 and 3. The answer was true when read; nothing keeps it true. The Python docs give the classic case: checking `os.access()` before `open()` "creates a security hole, because the user might exploit the short time interval between checking and opening the file to manipulate it", and recommend EAFP ("easier to ask forgiveness than permission"): attempt the operation and handle its error ([os § os.access](https://docs.python.org/3.12/library/os.html#os.access)).

There are three ways to close the gap or live with it:

- **One operation.** Let the operating system do check and act in one call: `open(path, "x")` for "create if absent" ([Create-or-fail](create-or-fail.md)), `"a"` for "add at the end" ([Append-only logs](append-only-logs.md)), `os.replace` for "swap in the new version" ([Torn writes](torn-writes.md)).
- **Lock.** Hold an exclusive lock from before the check until after the act, so only one process is ever in the gap. On Unix, `fcntl.flock(f, fcntl.LOCK_EX)` takes one on an open file and blocks until no other process holds it ([fcntl § flock](https://docs.python.org/3.12/library/fcntl.html#fcntl.flock)).
- **Tolerate.** Let the race happen and make everything downstream accept the outcome, when the window is small and the damage is visible and cheap.

Two processes start at once, each queueing session `s1` only if it is not yet queued, with a 0.1-second pause standing in for the gap:

```
def queue_once(sid, locked):
    with open("queue.lock", "w") as lock:
        if locked:
            fcntl.flock(lock, fcntl.LOCK_EX)
        ids = [json.loads(l)["id"] for l in Q.read_text().splitlines()]
        if sid not in ids:                          # check
            time.sleep(0.1)
            with Q.open("a") as f:                  # act
                f.write(json.dumps({"id": sid}) + "\n")
```

```
unlocked ['{"id": "s1"}', '{"id": "s1"}']
locked ['{"id": "s1"}']
```

Without the lock, both checked before either appended, and `s1` was queued twice. With it, the second process waited at `flock` until the first closed `queue.lock`, then saw `s1` and did nothing.

**What `threading.Lock` does not do.** A `threading.Lock` serializes threads inside one process. Two processes each have their own copy, so it cannot protect a file two programs share; a file lock is held by the operating system and seen by every process that asks for it. A database gives the same guarantee for rows, with a unique constraint or a transaction; plain files have only the one-operation calls above and locks.

### Rules

**Treat a check's answer as stale the moment it returns.** Where an operation can fail on its own, skip the check and handle the failure: open with `"x"` and catch `FileExistsError`, instead of `exists()` then `open`. A check is still useful to report a problem early, but the act must not trust it.

**A lock covers the check and the act together, and binds only processes that take it.** Locking only the write leaves the gap open. And file locks are advisory: "all processes that have access to a file must cooperate and use the advisory mechanism before doing I/O on the file" ([POSIX fcntl § Rationale](https://pubs.opengroup.org/onlinepubs/9799919799/functions/fcntl.html#tag_17_139_08)). A program that writes without calling `flock` is not stopped. With `LOCK_NB`, a second holder fails at once instead of waiting:

```
BlockingIOError(35, 'Resource temporarily unavailable')
```

The lock goes away when every descriptor for that open file is closed ([flock(2) § Description](https://man7.org/linux/man-pages/man2/flock.2.html#DESCRIPTION)), so a crashed holder does not leave it stuck.

**Tolerating means fixing the outcome where it is read.** If two writers can both act, every reader must accept the result: a duplicate queue entry is listed once, a second file with the same number is noticed. To drop duplicates and keep first-seen order, `list(dict.fromkeys(["s1", "s2", "s1"]))` gives `['s1', 's2']`; a `set` drops them but loses the order. Name the tolerated race in a comment where it happens, so the next reader knows it was chosen.

## In this repo

No file in the repo is locked. Every check-then-act window is either closed by a one-operation call or tolerated, and each tolerated one is named in a comment or an ADR.

### Map

| Check, then act | Window | Handling | Code |
|---|---|---|---|
| Highest ADR number, then create `NNNN-slug.md` | Two `adr` runs at once | Tolerated; `"x"` stops a same-name overwrite | `6c3f50b:learning_curve/adr.py:L84-89` |
| Id queued?, then append | Two hooks in the same second | Tolerated; the reader dedupes | `6c3f50b:learning_curve/course.py:L208-214`, `6c3f50b:learning_curve/course.py:L178-180` |
| Note path free?, then write | Between `plan_concept` and the write | `"x"` refuses; `notes` reports what was written | `6c3f50b:learning_curve/concept.py:L96-97`, `6c3f50b:learning_curve/concept.py:L134`, `6c3f50b:learning_curve/notes.py:L66-75` |

### Traced flow: a session queued twice

1. **Entry, twice.** Two `SessionEnd` hooks ran for every session: the plugin's, and a copy in local settings ([ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md)).
2. **Check.** Both read the queue and found the id absent (`6c3f50b:learning_curve/course.py:L208-209`):

   ```
   if session_id in _queued_ids(queue):
       return
   ```

3. **Act.** Both appended. 3 of 18 queued sessions were queued twice ([ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md)).
4. **Fix at the source.** The local hook was removed, so one process runs the check (ADR 0097).
5. **Tolerate at the reader.** `pending`, behind `course queue`, dedupes, so a duplicate that does get in is listed once (`6c3f50b:learning_curve/course.py:L178-180`):

   ```
   ids = [e["session_id"] for e in _read_queue(_queue_path(root / _COURSE_DIR))]
   # dedupe in queue order: two hooks racing past session_end's queued check append an id twice
   return sorted(dict.fromkeys(ids), key=lambda sid: _started_at(root, sid))
   ```

   A test doubles the queue's contents and checks `s1` is listed once (`6c3f50b:tests/test_course.py:L99-104`).

The ADR-number race is tolerated by decision. `write_adr` computes the next number, then creates the file; two writers with different titles can pick the same number. Decision: **accept the next-number race** ([ADR 0012](../../decisions/0012-accept-the-next-number-race-in-the-adr-writer.md)). A lock fixes it; a retry on `FileExistsError` fixes only same-title collisions. The CLI is single-user with a confirm step, the worst case is a visible duplicate number, and `"x"` never overwrites. The named cost: duplicate numbers would break `superseded-by-NNNN` links if writers ran in parallel. The code says so at the site (`6c3f50b:learning_curve/adr.py:L86-87`).

Notes: [Two writers can both pass a check-then-append; dedupe where you read](../../concepts/two-writers-can-both-pass-a-check-then-append-dedupe-where-y.md), [Exclusive-create mode closes the check-then-write race](../../concepts/exclusive-create-mode-closes-the-check-then-write-race.md), [A resumed session ends twice: copy again, queue once](../../concepts/a-resumed-session-ends-twice-copy-again-queue-once.md)

## Footnotes

- `next_number` takes the highest number plus one, not a count of files, so a gap in the numbering never yields a taken number (`6c3f50b:learning_curve/adr.py:L18-27`).
- The note-path window: `notes` checks every path before writing any, but a file can appear in between. The write loop catches that as a `note_conflict` and lists the notes already written (`6c3f50b:learning_curve/notes.py:L70-75`); see [All-or-nothing batches](all-or-nothing-batches.md).

## Sources

- [os § os.access](https://docs.python.org/3.12/library/os.html#os.access), accessed 2026-12-27
- [fcntl § flock](https://docs.python.org/3.12/library/fcntl.html#fcntl.flock), accessed 2026-12-27
- [POSIX fcntl § Rationale](https://pubs.opengroup.org/onlinepubs/9799919799/functions/fcntl.html#tag_17_139_08), accessed 2026-12-27
- [flock(2) § Description](https://man7.org/linux/man-pages/man2/flock.2.html#DESCRIPTION), accessed 2026-12-27
