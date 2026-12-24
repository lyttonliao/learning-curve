# History and renames

## The concept

Code shows what a program does now. History answers two other questions: what changed since a given commit, and why it changed.

**Git stores snapshots, not renames.** Each commit holds a whole tree (see [Reading a commit](reading-a-commit.md)). Moving `old.py` to `new.py` leaves, in the next tree, one path gone and one path added; nothing records the move. `git diff` works out renames afterwards. With `--find-renames`, it pairs a deleted file with an added file whose contents are similar enough, by default when at least 50% of the file is unchanged ([git-diff § --find-renames](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt---find-renamesn), [gitdiffcore § diffcore-rename](https://git-scm.com/docs/gitdiffcore#_diffcore_rename_for_detecting_renames_and_copies)).

**It pairs only the paths the diff can see.** A pathspec limits the files first, and rename detection runs on what is left ([gitdiffcore § The chain of operation](https://git-scm.com/docs/gitdiffcore#_the_chain_of_operation)). In a scratch repo, commit `aeba7e1` holds `old.py` with lines `1` to `4`; the next commit moves it to `new.py` and changes line 4 to `four`. Asking about the old path alone shows a deletion, because `new.py` is outside the diff:

```
$ git diff --find-renames aeba7e1 HEAD -- old.py
diff --git a/old.py b/old.py
deleted file mode 100644
...
-1
-2
-3
-4
```

Asking about both paths lets git pair them and show only the real change:

```
$ git diff --find-renames aeba7e1 HEAD -- old.py new.py
diff --git a/old.py b/new.py
similarity index 54%
rename from old.py
rename to new.py
...
 3
-4
+four
```

To learn the new name when you only know the old one, diff the whole tree and keep only renames:

```
$ git diff --find-renames --name-status --diff-filter=R aeba7e1 HEAD
R054	old.py	new.py
```

**The reason is in the commit body.** A commit message is a short subject line, a blank line, then a body. Pro Git passes on the Git project's rule that the body should "include your motivation for the change and contrast its implementation with previous behavior" ([Pro Git § Commit Guidelines](https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project#_commit_guidelines)). `git log --oneline` prints only the subject, so it drops the reason. In this repo:

```
$ git log --oneline -1 a5285dc
a5285dc fix(code): follow renames in diff_since
$ git log -1 --format='%h %as %s%n%b' a5285dc
a5285dc 2026-12-21 fix(code): follow renames in diff_since
A pathspec limited to the old path hides the new one, so git showed a moved file as deleted and drift review could rule its lesson gone.
```

The subject says what changed; only the body says why, and no line of code says it.

This repo does both. `diff_since` looks up the new name in the whole tree, then diffs old and new paths together (`6c3f50b:learning_curve/code.py:L48-53`):

```
# git pairs a rename only when it sees both paths, so look for the new one in the whole tree
renames = diff("--name-status", "--diff-filter=R", "-z", sha, "HEAD").split("\0")
```

`history` prints every commit's body, not just its subject (`6c3f50b:learning_curve/code.py:L129`):

```
["git", "-C", str(root), "log", "-z", "--format=%h %as %s%n%b", sha, "--"]
```

## In this repo

### Map

| Code | Job |
|---|---|
| `diff_since` | One cited file's diff from its pinned commit to `HEAD`, following a rename (`6c3f50b:learning_curve/code.py:L33-53`) |
| `drift` | For one note, the diff of each cited file that changed, under the note's refs into it (`6c3f50b:learning_curve/code.py:L177-200`) |
| `report_drift` | Runs `drift` over every note given; collects bad notes as JSON errors (`6c3f50b:learning_curve/code.py:L218-229`) |
| `history` | Every commit message, body included, that touched an area's paths, in pages (`6c3f50b:learning_curve/code.py:L119-149`) |
| drift skill | Tells the model a diff starting with `rename from` is a moved file (`6c3f50b:skills/drift/SKILL.md:L26`) |

### Traced flow: `code drift docs/concepts/<note>.md`

1. `main` sends `drift` straight to `report_drift`, before resolving `--rev`: each ref already names its own commit (`6c3f50b:learning_curve/code.py:L258-259`).
2. `drift` reads the note's sources, checks each code ref still resolves, and groups refs by `(sha, path)`, so a file cited three times gets one diff (`6c3f50b:learning_curve/code.py:L186-194`).
3. For each file it calls `diff_since(root, sha, path)` and keeps only files whose diff is not empty (`6c3f50b:learning_curve/code.py:L195-199`).
4. `diff_since` asks for the renames across the whole tree since `sha` and reads them in threes, status, old path, new path, into an old-to-new map (`6c3f50b:learning_curve/code.py:L49-50`).
5. If the cited path was renamed, it diffs both paths; otherwise just the one (`6c3f50b:learning_curve/code.py:L51-53`).
6. The report prints `# <note>`, then each changed file's refs and diff (`6c3f50b:learning_curve/code.py:L200`). The model reads it under the drift skill and rules the note unchanged, changed or gone.

A test moves `old.py` to `new.py`, changes one line, and asserts the diff says `rename from old.py` and holds `-4` / `+four` but not `-1` (`6c3f50b:tests/test_code.py:L214-222`). Before the fix, the same case read as a deleted file, and a drift review could have ruled the note's lesson gone (commit `a5285dc`).

That split is [ADR 0092](../../decisions/0092-drift-review-code-gathers-the-diff-the-model-judges-the-less.md). The problem: a diff alone does not say whether a lesson changed; a rename keeps it, a deleted feature ends it. The options: code flags every changed file stale, or code gathers the diff and the model judges the lesson. The choice: code gathers, the model judges. A wrong rename diff would feed the model a wrong "gone", which is why `diff_since` must follow the move.

`history` feeds the harvest's subagents, one per area, which read every page of their area's messages: [ADR 0103](../../decisions/0103-holistic-harvest-fans-out-one-subagent-per-area-history-page.md). The problem: an area's messages can pass the 100,000-char read cap. The options: filter commits past the cap (ADR 0102, now superseded), reject the area, or split the history into pages. The choice: pages split at commit boundaries, so no commit is cut or dropped (`6c3f50b:learning_curve/code.py:L138-149`).

## Footnotes

- Rename detection is a similarity guess, not a record: a file that was split or mostly rewritten falls under 50% and shows as deleted, so the drift skill has the model search `HEAD` before ruling a lesson gone (`6c3f50b:skills/drift/SKILL.md:L34`).
- `diff_since` passes `--no-ext-diff --no-color`, so a user's diff tool or color setting cannot change the text the model reads (`6c3f50b:learning_curve/code.py:L41`).

## Sources

- [git-diff § --find-renames](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt---find-renamesn), accessed 2026-12-23
- [gitdiffcore § diffcore-rename](https://git-scm.com/docs/gitdiffcore#_diffcore_rename_for_detecting_renames_and_copies), accessed 2026-12-23
- [gitdiffcore § The chain of operation](https://git-scm.com/docs/gitdiffcore#_the_chain_of_operation), accessed 2026-12-23
- [Pro Git § Commit Guidelines](https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project#_commit_guidelines), accessed 2026-12-23
