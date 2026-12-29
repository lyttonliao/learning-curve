# Safe file writes

A program that writes files can be killed, run out of disk, or run twice at once. Each of those can leave a file overwritten, half-written, or holding a lost update, and ordinary `open(path, "w")` protects against none of them.

## The model

Writing one file starts with a **name**: the path the program builds, which must stay inside the directory it means to write in. Then come four stages. **Open**: the mode decides what happens to an existing file, created, emptied, kept, or refused, before any byte is written. **Write**: bytes go into Python's buffer, then into the operating system's cache. **Close**: the buffer is flushed to the operating system; only `fsync` makes the operating system put the bytes on the device. **Publish**: the name readers use points at the finished file; a rename can swap that name in one atomic step. Around every stage are other processes, which can act between any two of your calls, and other files, since a file system has no transaction that commits several files together. Each section is one of these places where a write goes wrong, and the technique that makes it either complete or harmless.

| Part of the model | Question | Section |
|---|---|---|
| Open | How do I create a file without overwriting one? | Create-or-fail |
| Write, close, publish | What does a crash mid-write leave, and how do I replace a file safely? | Torn writes |
| Open and write, many writers | How do several processes add to one file? | Append-only logs |
| Between calls | What if the state changes between my check and my write? | Check-then-act races |
| Several files | How do I write a group of files all or nothing? | All-or-nothing batches |
| Name, before open | How do I build a path from a name I did not choose? | Untrusted names as paths |

In this repo, every file a user keeps (ADRs, concept notes) is created with mode `"x"`, so a command never overwrites one; the session queue is an append-only log written by a hook that can run twice at once; a batch of notes is checked in full before the first write; and a session id or note slug from outside is checked against an allowlist before it becomes a filename. The risks the repo accepts, such as the queue's in-place rewrite and the ADR-number race, are named at the code in comments that start with `shortcut:`.

## Sections

1. [Create-or-fail](create-or-fail.md) (used): open, and what each mode does to an existing file.
2. [Torn writes](torn-writes.md) (used): write, close and publish; buffers, `fsync` and write-aside-then-rename.
3. [Append-only logs](append-only-logs.md) (used): open and write with many writers; append mode and JSON Lines.
4. [Check-then-act races](check-then-act-races.md) (used): between calls; one-operation calls, locks, tolerating.
5. [All-or-nothing batches](all-or-nothing-batches.md) (used): several files; pre-flight and staged writes.
6. [Untrusted names as paths](untrusted-names-as-paths.md) (used): the name, before open; path traversal, allowlists and containment checks.

The cited Python docs are for 3.12, the repo's floor. POSIX pages describe what conforming systems must do; the Linux man pages cited add notes specific to Linux. The examples were run on macOS.

## Sources

None; each section cites its own.
