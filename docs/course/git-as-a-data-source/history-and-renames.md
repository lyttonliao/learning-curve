# History and renames

## The concept

A tool that asks "what changed in this file since that commit, and why?" has to get two things from git that git never stored: the change itself, and the file's new name if it moved. Ask the wrong way and a moved file reads as deleted, and the reason for a change is nowhere in the diff.

### What history is

Git stores snapshots, not changes: each commit holds a whole tree and the SHAs of its parents (see [Reading a commit](reading-a-commit.md)). Every change, rename or log is computed when you ask, in four stages:

1. **Walk.** `git log <rev>` lists the commits reachable from `<rev>` by following parent links, newest first; `A..B` means reachable from `B` but not from `A` ([git-log § Description](https://git-scm.com/docs/git-log#_description)). A pathspec keeps only commits that changed a matching path.
2. **Compare.** `git diff A B` compares two trees path by path and yields one *filepair* per path that differs: added, deleted or modified ([gitdiffcore § The chain of operation](https://git-scm.com/docs/gitdiffcore#_the_chain_of_operation)). A pathspec limits which paths enter.
3. **Pair.** With `--find-renames` (`-M`), git merges a deleted file and an added file into one rename when their contents are similar enough, by default when at least 50% of the file has not changed ([git-diff § --find-renames](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt---find-renamesn), [gitdiffcore § diffcore-rename](https://git-scm.com/docs/gitdiffcore#_diffcore_rename_for_detecting_renames_and_copies)).
4. **Explain.** Each commit's message is a subject line, a blank line, then a body; the body is where the author says why ([Pro Git § Commit Guidelines](https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project#_commit_guidelines)).

In a scratch repo, commit `8782749` adds `old.py` with lines `1` to `4`; commit `a05d058` moves it to `new.py` and changes line 4; commit `b8dda20` adds `other.txt`. A diff that sees both paths finds the rename and shows only the real change:

```
$ git log --oneline 8782749..HEAD
b8dda20 add other
a05d058 refactor: move old.py to new.py
$ git diff --find-renames 8782749 HEAD -- old.py new.py
diff --git a/old.py b/new.py
similarity index 54%
rename from old.py
rename to new.py
...
 3
-4
+four
```

Limit the same diff to the old path, and the rename is gone. The pathspec ran at stage 2, so `new.py` never reached stage 3 and `old.py` had nothing to pair with:

```
$ git diff --find-renames 8782749 HEAD -- old.py
diff --git a/old.py b/old.py
deleted file mode 100644
...
-1
-2
-3
-4
```

**What `diff` does not do.** Unix `diff old.py new.py` compares the two files you name. `git diff` gets two whole trees and must decide which file on one side corresponds to which on the other; for a rename it guesses from content, because no commit records "moved".

### Rules

**A rename is a similarity guess, not a record.** In a second scratch repo, move a file and rewrite three of its five lines, and it falls under 50%: git reports a delete and an add. A lower threshold pairs them:

```
$ git diff --find-renames --name-status HEAD~1 HEAD
A	new.py
D	old.py
$ git diff --find-renames=30% --name-status HEAD~1 HEAD
R040	old.py	new.py
```

A file split in two or mostly rewritten is never reported as moved, so a tool that reads "deleted" should still search for the code before concluding it is gone.

**To learn a file's new name, diff the whole tree for renames.** With only the old name known, leave out the pathspec and keep only renames (a program parsing this adds `-z`, see [Pathspecs and machine output](pathspecs-and-machine-output.md)):

```
$ git diff --find-renames --name-status --diff-filter=R 8782749 HEAD
R054	old.py	new.py
```

Then diff the old and new path together, as above.

**`git log -- <path>` stops at a rename; `--follow` continues past it.** `--follow` lists one file's history "beyond renames", and works for a single file only ([git-log § --follow](https://git-scm.com/docs/git-log#Documentation/git-log.txt---followmerges)):

```
$ git log --oneline -- new.py
a05d058 refactor: move old.py to new.py
$ git log --oneline --follow -- new.py
a05d058 refactor: move old.py to new.py
8782749 add old.py
```

**The why is in the body, so read it.** Pro Git passes on the Git project's advice that the body "include your motivation for the change and contrast its implementation with previous behavior". `--oneline` and `%s` print the subject only; `%b` prints the body:

```
$ git log -1 --format=%s a05d058
refactor: move old.py to new.py
$ git log -1 --format='%h %s%n%b' a05d058
a05d058 refactor: move old.py to new.py
The module name collided with a stdlib import, so callers got the
wrong module.
```

The subject says what changed; only the body says why.

## In this repo

Drift review asks what changed in each cited file since the commit a note pins, and the harvest reads why each area's code changed. Its convention: `diff_since` always looks for the new name across the whole tree before diffing one path, and `history` always prints bodies with `%b`.

### Map

| Code | Job |
|---|---|
| `diff_since` | One cited file's diff from its pinned commit to `HEAD`, following a rename (`6c3f50b:learning_curve/code.py:L33-53`) |
| `drift` | For one note, the diff of each cited file that changed, under the note's refs into it (`6c3f50b:learning_curve/code.py:L177-200`) |
| `report_drift` | Runs `drift` over every note given; collects bad notes as JSON errors (`6c3f50b:learning_curve/code.py:L218-229`) |
| `history` | Every commit message, body included, that touched an area's paths, in pages (`6c3f50b:learning_curve/code.py:L119-149`) |
| drift skill | Tells the model a diff starting with `rename from` is a moved file (`6c3f50b:skills/drift/SKILL.md:L26`) |

### Traced flow: `code drift docs/concepts/<note>.md`

1. **Start points.** `main` sends `drift` straight to `report_drift`, before resolving `--rev`: each ref already names its own commit (`6c3f50b:learning_curve/code.py:L258-259`). `drift` reads the note's sources, checks each code ref still resolves, and groups refs by `(sha, path)`, so a file cited three times gets one diff (`6c3f50b:learning_curve/code.py:L186-194`).
2. **Compare and pair, whole tree.** For each file, `diff_since(root, sha, path)` asks for the renames across the whole tree since `sha` and reads them in threes, status, old path, new path, into an old-to-new map (`6c3f50b:learning_curve/code.py:L49-50`).
3. **Compare and pair, one file.** If the cited path was renamed, it diffs both paths; otherwise just the one (`6c3f50b:learning_curve/code.py:L51-53`). `drift` keeps only files whose diff is not empty (`6c3f50b:learning_curve/code.py:L195-199`).
4. **Report.** The report prints `# <note>`, then each changed file's refs and diff (`6c3f50b:learning_curve/code.py:L200`). The model reads it under the drift skill and rules the note unchanged, changed or gone.

A test moves `old.py` to `new.py`, changes one line, and asserts the diff says `rename from old.py` and holds `-4` / `+four` but not `-1` (`6c3f50b:tests/test_code.py:L214-222`). Before the fix, the same case read as a deleted file; the body of commit `a5285dc` says why it mattered: "A pathspec limited to the old path hides the new one, so git showed a moved file as deleted and drift review could rule its lesson gone."

That split is [ADR 0092](../../decisions/0092-drift-review-code-gathers-the-diff-the-model-judges-the-less.md). The problem: a diff alone does not say whether a lesson changed; a rename keeps it, a deleted feature ends it. The options: code flags every changed file stale, or code gathers the diff and the model judges the lesson. The choice: code gathers, the model judges. A wrong rename diff would feed the model a wrong "gone", which is why `diff_since` must follow the move.

**Walk and explain.** `history` walks `git log` up to the resolved SHA, limited to an area's paths, and prints each commit's body with `%b` (`6c3f50b:learning_curve/code.py:L128-135`). It feeds the harvest's subagents, one per area, which read every page of their area's messages: [ADR 0103](../../decisions/0103-holistic-harvest-fans-out-one-subagent-per-area-history-page.md). The problem: an area's messages can pass the 100,000-char read cap. The options: filter commits past the cap (ADR 0102, now superseded), reject the area, or split the history into pages. The choice: pages split at commit boundaries, so no commit is cut or dropped (`6c3f50b:learning_curve/code.py:L138-149`).

Notes: [git pairs a rename only when the diff sees both paths](../../concepts/git-pairs-a-rename-only-when-the-diff-sees-both-paths.md), [Commit bodies carry the reasons code cannot show](../../concepts/commit-bodies-carry-the-reasons-code-cannot-show.md)

## Footnotes

- The drift skill has the model search `HEAD` before ruling a lesson gone, because a split or mostly rewritten file falls under the rename threshold (`6c3f50b:skills/drift/SKILL.md:L34`).
- `diff_since` passes `--no-ext-diff --no-color`, so a user's diff tool or color setting cannot change the text the model reads (`6c3f50b:learning_curve/code.py:L41`).

## Sources

- [git-log § Description](https://git-scm.com/docs/git-log#_description), accessed 2026-12-27
- [git-log § --follow](https://git-scm.com/docs/git-log#Documentation/git-log.txt---followmerges), accessed 2026-12-27
- [git-diff § --find-renames](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt---find-renamesn), accessed 2026-12-24
- [gitdiffcore § diffcore-rename](https://git-scm.com/docs/gitdiffcore#_diffcore_rename_for_detecting_renames_and_copies), accessed 2026-12-24
- [gitdiffcore § The chain of operation](https://git-scm.com/docs/gitdiffcore#_the_chain_of_operation), accessed 2026-12-24
- [Pro Git § Commit Guidelines](https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project#_commit_guidelines), accessed 2026-12-24
