# Safe file writes

learning-curve's output is files: ADRs, concept notes, a session queue, transcript copies, a hook log. Some are committed and read for months; one is appended to by a hook that runs at every session end, possibly two at once. A write that overwrites a note, leaves half a batch on disk, or corrupts the queue loses work the user cannot easily recreate. This chapter is the set of techniques the repo uses to make each write either complete or harmless.

## What the topic is made of

Each technique answers one way a write goes wrong:

| What goes wrong | Technique |
|---|---|
| A new file silently replaces an existing one | Create-or-fail |
| A batch fails halfway, leaving some files written | All-or-nothing batches |
| Two writers rewrite one file and one update is lost | Append-only logs |
| A write stops partway and leaves a partial line | Torn writes |
| The state changes between checking it and acting on it | Check-then-act races |

The common thread: decide what a failure leaves on disk before writing the code, and pick the cheapest technique that makes that state acceptable. The repo accepts some of these risks on purpose and says so in code comments that start with `shortcut:`.

## Sections

1. [Create-or-fail](create-or-fail.md) (used)
2. [All-or-nothing batches](all-or-nothing-batches.md) (used)
3. [Append-only logs](append-only-logs.md) (used)
4. [Torn writes](torn-writes.md) (used)
5. [Check-then-act races](check-then-act-races.md) (used)

## Sources

None; each section cites its own.
