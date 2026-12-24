# Git as a data source

learning-curve cites code as `<sha>:<path>:L<n>`, and a model writes those citations from what the `code` commands print. If git's answer is wrong, the citation is wrong, and it is committed into a note. This chapter is about asking git questions from a program and getting exact answers.

## The model

Git stores a project as objects named by a hash of their contents: a *blob* holds a file, a *tree* lists a folder, a *commit* points at one tree plus its message. Names such as `HEAD` point at commits and move; a hash never does. A program asks git about these objects in three steps. It names a commit and a path. It passes paths, which git reads as patterns. It reads back records that git formats for a terminal unless asked otherwise. Git keeps no record of changes: a diff or a log compares two snapshots and infers what changed, renames included. What enters a snapshot at all is decided earlier, by the ignore rules.

| Part of the model | Question | Section |
|---|---|---|
| Objects and names | What did this file hold at that commit? | Reading a commit |
| Paths in, records out | Which paths, and where does one record end? | Pathspecs and machine output |
| Comparing snapshots | What changed since, and why? | History and renames |
| What enters a snapshot | Which files reach the repo at all? | Ignoring files |

Each trap in this chapter shows only on input the happy path never has, such as a file named `[id].tsx`, so every section tests against a throwaway repo.

## Sections

1. [Reading a commit](reading-a-commit.md) (used): objects and names.
2. [Pathspecs and machine output](pathspecs-and-machine-output.md) (used): paths in, records out.
3. [History and renames](history-and-renames.md) (used): comparing snapshots.
4. [Ignoring files](ignoring-files.md) (used): what enters a snapshot.

## Sources

None; each section cites its own.
