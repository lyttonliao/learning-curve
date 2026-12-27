# Git as a data source

Many tools read a repository rather than a working folder: a code indexer, a changelog generator, a CI step that diffs a branch, a linter that checks only changed files. Each one asks git questions from a program, and git's defaults answer for a person at a terminal, so a program that does not ask exactly gets answers that are wrong only on unusual input.

## The model

Git stores a project as immutable *objects* named by a hash of their contents: a *blob* holds a file, a *tree* lists a folder, a *commit* points at one tree, its parent commits and a message. *Refs* such as a branch or `HEAD` are movable names for commits; a program resolves a ref to a SHA once and reads from that. It talks to git in arguments and output: paths go in as *pathspecs*, which are patterns, and records come back in a human format unless the program asks for a machine one. Git records no changes: a diff or a log compares snapshots and infers what changed, renames included. And what enters a snapshot at all is decided before the commit, by ignore rules.

| Part of the model | Question a program asks | Section |
|---|---|---|
| Objects and refs | What did this file hold at that commit? | Reading a commit |
| Paths in, records out | Which paths, and where does one record end? | Pathspecs and machine output |
| Comparing snapshots | What changed since, and why? | History and renames |
| What enters a snapshot | Which files reach the repo at all? | Ignoring files |

## In this repo

learning-curve cites code as `<sha>:<path>:L<n>`, and a model writes those citations from what the `code` CLI prints. The CLI reads files at a pinned commit, passes paths from notes back to git, diffs cited files to review drift, and reads commit bodies for the harvest; `course init` decides which of its own files a user's repo ignores. If git's answer is wrong, the citation is wrong, and it is committed into a note. Each trap in this chapter shows only on input the happy path never has, such as a file named `[id].tsx`, so every section tests against a throwaway repo.

## Sections

1. [Reading a commit](reading-a-commit.md) (used): objects and refs; how `<sha>:<path>` reaches a file, and plumbing versus porcelain.
2. [Pathspecs and machine output](pathspecs-and-machine-output.md) (used): paths in, records out.
3. [History and renames](history-and-renames.md) (used): comparing snapshots, rename detection and commit bodies.
4. [Ignoring files](ignoring-files.md) (used): what enters a snapshot.

## Sources

None; each section cites its own.
