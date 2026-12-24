# Git as a data source

learning-curve reads code through git, not through the working tree. `code tree` and `code files` print a repo as it stood at one commit; `code history` prints the messages of the commits that touched an area; `code drift` diffs a note's cited file from its pinned commit to `HEAD`; `code refs` checks every `<sha>:<path>:L<n>` against the blob at that commit. A model reads that output and cites it, so a wrong answer from git becomes a wrong citation in a committed note. This chapter is about asking git questions from a program and getting answers that are exact.

## What the topic is made of

Each section answers one question a program asks git, and the trap in the obvious way to ask it:

| Question | Trap | Section |
|---|---|---|
| What did this file hold at that commit? | A name like `HEAD` moves; a command can answer for a directory as if it were a file | Reading a commit |
| Which paths, and where does one record end? | A path is read as a pattern; messages and paths can hold newlines | Pathspecs and machine output |
| What changed since, and why? | A diff limited to one path cannot see its rename; the reason is in the body, not the subject | History and renames |
| Which files reach the repo at all? | An ignore rule that matches more, or less, than meant | Ignoring files |

The common thread: use the commands git makes for scripts, pass names git cannot reinterpret, and test against a real throwaway repo. Each trap shows only on input the happy path never has, such as a file named `[id].tsx`.

## Sections

1. [Reading a commit](reading-a-commit.md) (used)
2. [Pathspecs and machine output](pathspecs-and-machine-output.md) (used)
3. [History and renames](history-and-renames.md) (used)
4. [Ignoring files](ignoring-files.md) (used)

## Sources

None; each section cites its own.
