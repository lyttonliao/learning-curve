# All-or-nothing batches

## The concept

Some writes belong together: every note from one session, every file of a generated release. If the third of five writes fails, the first two are on disk and the rest are not, and a retry of the whole batch now collides with the two it already wrote.

### What an all-or-nothing batch is

An all-or-nothing batch is a group of writes that leaves the disk in one of two states: every file written, or none. Databases call this atomic commit: "either all database changes within a single transaction occur or none of them occur" ([Atomic Commit In SQLite § Introduction](https://www.sqlite.org/atomiccommit.html#_introduction)). A file system has no such thing across files: each `open`, `write` and `os.replace` is a separate call. So a batch of files gets its all-or-nothing from how the program orders its work, in three stages:

1. **Plan.** Work out every target path and every file's content, and run every check that could fail: a taken name, a missing file to update, invalid data. Write nothing.
2. **Write.** Only if the whole plan passed, write each file, each with its own protection (`"x"` for new files, write-aside for replacements).
3. **Finish or undo.** Either every file is in place, or the program undoes what it wrote, or at least reports exactly what it wrote.

Stage 1 alone is a **pre-flight**: it makes every failure you can predict happen before the first write. Undo in stage 3 needs more: the batch must be staged so it can be thrown away.

A batch of three notes, `a.md`, `b.md`, `c.md`, where `c.md` already exists. Written one by one with `"x"`, then retried after the clash is cleared:

```
naive FileExistsError: [Errno 17] File exists: 'notes/c.md' | on disk: ['a.md', 'b.md', 'c.md']
naive retry FileExistsError: [Errno 17] File exists: 'notes/a.md' | on disk: ['a.md', 'b.md']
```

The first run wrote two notes, then failed. The retry failed on the batch's own first note: the batch can no longer be rerun as it is. With a pre-flight that checks every path before writing:

```
preflight FileExistsError: taken: ['c.md']; nothing written | on disk: ['c.md']
preflight retry ok ['a.md', 'b.md', 'c.md']
```

**What a database transaction does that this does not.** A transaction can undo. SQLite, before changing a page, writes its original content to a rollback journal, which "contains all information needed to restore the database back to its original state" ([Atomic Commit In SQLite § Creating A Rollback Journal File](https://www.sqlite.org/atomiccommit.html#_creating_a_rollback_journal_file)); after a crash, it reads the original pages back out of the journal and writes them where they came from, so the half-done transaction is gone ([Atomic Commit In SQLite § Rolling Back Incomplete Changes](https://www.sqlite.org/atomiccommit.html#_rolling_back_incomplete_changes)). A pre-flight cannot undo anything: it only makes failure unlikely before the first write.

### Rules

**A pre-flight predicts; it does not guarantee.** It catches the failures a check can see. It cannot catch a disk that fills on write two, a permission error, or another process creating a file after the check ([Check-then-act races](check-then-act-races.md)). So keep each write's own protection. The plan found every path free, then another process created `c.md`:

```
[Errno 17] File exists: 'notes/c.md'; already written: notes/a.md, notes/b.md
another process
```

`"x"` refused, and the other process's file survived.

**When a write fails mid-batch, say what was written.** Without undo, the caller's only way to recover is to know which files are on disk. Put the written paths in the error, as above, so a person or a retry can remove or skip them.

**Undo needs a staged write, and even that is not one step.** Write every file into a temporary directory beside the targets, then `os.replace` each into place ([os § os.replace](https://docs.python.org/3.12/library/os.html#os.replace)). A failure while writing the stage leaves the targets untouched; a crash between two renames still leaves part of the batch in place:

```
c.md: dropped a section | on disk: []
crash between renames | on disk: ['a.md']
```

For a guarantee across a crash you need a journal, as SQLite keeps, or a store with transactions; for files under version control, committing the batch in git gives a state to roll back to.

**Make a dry run the plan itself.** A "check" mode that runs stage 1 and stops before stage 2 cannot pass a batch the real write then rejects. A separate validator can drift from what the write checks.

## In this repo

`notes` writes a batch of concept notes, one per concept in the payload a skill stages. It uses a pre-flight: every concept is planned before any is written, and `plan_concept` is the one function both the check and the write call.

### Map

| Piece | Code | Job |
|---|---|---|
| Plan | `concept.plan_concept` (`6c3f50b:learning_curve/concept.py:L85-121`) | Every check and the rendered text; writes nothing |
| Write | `concept.write_concept` (`6c3f50b:learning_curve/concept.py:L124-136`) | Plans again, then writes one file with `"x"` or `"w"` |
| Batch | `notes.main` (`6c3f50b:learning_curve/notes.py:L48-78`) | Plans all, then writes all, then reports |

### Traced flow: a payload `[A, B]` where B's slug is taken

1. **Plan.** `notes` plans every concept and collects every conflict (`6c3f50b:learning_curve/notes.py:L48-59`):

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

   B's plan raises `FileExistsError` from the `path.exists()` check (`6c3f50b:learning_curve/concept.py:L96-97`).

2. **Stop before writing.** `conflicts` is non-empty, so `main` returns before the write loop (`6c3f50b:learning_curve/notes.py:L60-61`). A is not written either. The skill fixes B (sets `updates`, or renames it) and reruns; A's slug is still free, so the retry passes.

3. **Write.** On a clean plan, the loop calls `write_concept` for each concept. It plans again and keeps `"x"` for a new note (`6c3f50b:learning_curve/concept.py:L132-135`), because the disk may have changed since step 1.

4. **Report a late failure.** If a write still fails, `notes` names the conflict and every note already written (`6c3f50b:learning_curve/notes.py:L70-75`):

   ```
   # the disk changed after pre-flight (TOCTOU), or a disk or permission failure
   except (OSError, ValueError) as e:
       conflict = isinstance(e, (FileExistsError, FileNotFoundError, ValueError))
       kind = "note_conflict" if conflict else "io_error"
       done = ", ".join(str(p) for p in written) or "none"
       return fail([{"type": kind, "loc": [i], "msg": f"{e}; already written: {done}"}])
   ```

   This replaced a traceback that hid which notes were on disk (commit `9ebd6a9`).

Decision: **a pre-flight pass** ([ADR 0050](../../decisions/0050-a-pre-flight-pass-makes-a-notes-payload-all-or-nothing-not-a.md)). Before it, `[A, B]` wrote A, failed on B, and the fixed rerun then failed on A's own slug. The option weighed was a staged write: every note to a temporary directory and `os.replace` each into place, or stage and commit the notes in git, so a failure can be undone. Pre-flight was chosen at notes-per-session scale; it leaves a full disk, a permission error mid-batch, or a concurrent edit to an updated note able to cause a partial write.

The dry run is the plan: `notes --check` runs every check, pre-flight included, prints the paths, and returns before the write loop (`6c3f50b:learning_curve/notes.py:L62-64`). Decision: **`--check` flag on `notes`** ([ADR 0055](../../decisions/0055-notes-check-dry-runs-the-write-path-instead-of-a-separate-va.md)), over a separate validator that could pass a payload the write then rejects.

Notes: [Pre-flight predicts all-or-nothing; only rollback guarantees it](../../concepts/pre-flight-predicts-all-or-nothing-only-rollback-guarantees.md), [Collect every input's errors before failing, so one bad file hides nothing](../../concepts/collect-every-input-s-errors-before-failing-so-one-bad-file.md)

## Footnotes

- `duplicate_target` catches two concepts in one payload that would write the same note; each alone plans fine (`6c3f50b:learning_curve/notes.py:L56-59`).
- An update's plan reads the existing note and refuses to move its category or part (`6c3f50b:learning_curve/concept.py:L99-108`), so that failure also surfaces before any write.

## Sources

- [Atomic Commit In SQLite § Introduction](https://www.sqlite.org/atomiccommit.html#_introduction), accessed 2026-12-27
- [Atomic Commit In SQLite § Creating A Rollback Journal File](https://www.sqlite.org/atomiccommit.html#_creating_a_rollback_journal_file), accessed 2026-12-27
- [Atomic Commit In SQLite § Rolling Back Incomplete Changes](https://www.sqlite.org/atomiccommit.html#_rolling_back_incomplete_changes), accessed 2026-12-27
- [os § os.replace](https://docs.python.org/3.12/library/os.html#os.replace), accessed 2026-12-27
