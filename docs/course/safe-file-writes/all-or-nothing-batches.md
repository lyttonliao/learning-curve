# All-or-nothing batches

## The concept

A batch is several writes that belong together, such as every note from one session. If the third of five writes fails, the first two are on disk and the rest are not, and a retry of the whole batch now collides with the first two.

Two ways to get all-or-nothing:

- **Check everything, then write.** Run every check that could fail before the first write. Predictable failures (a taken name, a missing file, invalid data) stop the batch while the disk is untouched. Unpredictable ones (disk full, permission denied mid-batch) can still leave a partial batch.
- **Write aside, then swap.** Write every file to a temporary location, then move each into place. `os.replace` renames a file over another, and "if successful, the renaming will be an atomic operation (this is a POSIX requirement)" ([os § os.replace](https://docs.python.org/3.12/library/os.html#os.replace)). Each file is then either old or new, never half-written, after a process crash; surviving power loss also needs an `fsync` before the rename. A batch of renames is still several operations, so true all-or-nothing across files needs more on top, such as a transaction, or a git commit to roll back to.

The first is cheap and covers what a user can cause. The second costs more code and covers what the machine can cause.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Plan | `concept.plan_concept` (`15a4854:learning_curve/concept.py:L66-104`) | Every check and the rendered text, no write. |
| Write | `concept.write_concept` (`15a4854:learning_curve/concept.py:L107-118`) | Plan again, then write one file. |
| Batch | `notes.main` (`15a4854:learning_curve/notes.py:L47-73`) | Plan all, then write all. |

### Traced flow: a payload `[A, B]` where B's slug is taken

1. `notes` plans every concept and collects conflicts (`15a4854:learning_curve/notes.py:L49-58`):

   ```
   for i, concept in enumerate(concepts):
       try:
           path, _ = plan_concept(concept, args.root)
       except (OSError, ValueError) as e:  # taken slug, missing note, dropped section
           conflicts.append({"type": "note_conflict", "loc": [i], "msg": str(e)})
           continue
       if path in targets:
           ...duplicate_target...
   ```

2. B's plan raises `FileExistsError`. `conflicts` is non-empty, so `main` returns before the write loop (`15a4854:learning_curve/notes.py:L59-60`). A is not written either.

3. The model fixes B (sets `updates`, or renames) and reruns. A's slug is still free, so the retry passes.

Decision: **a pre-flight pass** ([ADR 0050](../../decisions/0050-a-pre-flight-pass-makes-a-notes-payload-all-or-nothing-not-a.md)). Before it, `[A, B]` wrote A, failed on B, and the fixed rerun then failed on A's own slug. A staged write with `os.replace`, or committing the notes in git, would also undo a failure mid-batch. The pre-flight was chosen at notes-per-session scale; it leaves a full disk, a permission error or a concurrent edit able to cause a partial write.

## Footnotes

- `duplicate_target` catches two concepts in one payload that would write the same note; each alone plans fine (`15a4854:learning_curve/notes.py:L55-58`).
- `--check` returns after the plan, so a passing check is the same checks the write runs ([ADR 0055](../../decisions/0055-notes-check-dry-runs-the-write-path-instead-of-a-separate-va.md)).

## Sources

- [os § os.replace](https://docs.python.org/3.12/library/os.html#os.replace), accessed 2026-12-18
