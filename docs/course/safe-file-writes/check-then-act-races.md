# Check-then-act races

## The concept

A check-then-act race, also called time-of-check to time-of-use (TOCTOU), happens when code checks a condition and then acts on it as if it still held. Between the two steps, another process can change the state. The Python docs give the classic case: checking `os.access()` before `open()` "creates a security hole, because the user might exploit the short time interval between checking and opening the file to manipulate it". They recommend EAFP ("easier to ask forgiveness than permission"): try the operation and handle the error ([os § os.access](https://docs.python.org/3.12/library/os.html#os.access)).

Three fixes:

- **Make check and act one operation**, as `open(path, 'x')` does for "create if absent".
- **Lock**, so only one process runs the check-act pair at a time.
- **Tolerate the outcome**, if the window is small and the damage is visible and cheap to fix.

The third is a legitimate choice. It needs the failure to be named, so a reader knows it was chosen.

Example: `if session_id not in queue: append(session_id)`. Two processes both check before either appends; both append; the id is queued twice.

## In this repo

### Map

| Check, then act | Window | Handling | Code |
|---|---|---|---|
| Highest ADR number, then create `NNNN-slug.md` | Two concurrent `adr` runs | Tolerated; `'x'` stops a same-name overwrite | `15a4854:learning_curve/adr.py:L83-88` |
| Id in queue?, then append | Two hooks in the same second | Tolerated; readers dedupe | `15a4854:learning_curve/course.py:L193-199`, `15a4854:learning_curve/course.py:L163-165` |
| Slug free?, then write a note | Between plan and write | Tolerated; `'x'` stops the overwrite | `15a4854:learning_curve/concept.py:L78-79`, `15a4854:learning_curve/concept.py:L116` |

### Traced flow: a session queued twice

1. Two `SessionEnd` hooks run for one session: the plugin's, and a copy in local settings.
2. Both read the queue and find the id absent (`15a4854:learning_curve/course.py:L193-194`):

   ```
   if session_id in _queued_ids(queue):
       return
   ```

3. Both append. The queue now holds the id twice. This happened: 3 of 18 queued sessions were queued twice ([ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md)).
4. The fix came at two levels. At the source, the second hook was removed, so one process runs the check ([ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md)). At the reader, `pending` dedupes, so a duplicate that does get in is listed once (`15a4854:learning_curve/course.py:L163-165`):

   ```
   ids = [e["session_id"] for e in _read_queue(_queue_path(root / _COURSE_DIR))]
   # dedupe in queue order: two hooks racing past session_end's queued check append an id twice
   return sorted(dict.fromkeys(ids), key=lambda sid: _started_at(root, sid))
   ```

   `dict.fromkeys` keeps first-seen order and drops repeats.

The ADR number race is tolerated by decision. Decision: **accept the next-number race** ([ADR 0012](../../decisions/0012-accept-the-next-number-race-in-the-adr-writer.md)). A lock fixes it; a retry on `FileExistsError` fixes only same-title collisions. The CLI is single-user with a confirm step, the worst case is a visible duplicate number, and `'x'` never overwrites. The cost named: duplicate numbers would break `superseded-by-NNNN` links if writers ran in parallel. The code says so at the site (`15a4854:learning_curve/adr.py:L85-86`).

## Footnotes

- `next_number` takes the highest number plus one, not a count of files, so a gap never yields a taken number (`15a4854:learning_curve/adr.py:L17-26`).

## Sources

- [os § os.access](https://docs.python.org/3.12/library/os.html#os.access), accessed 2026-12-18
