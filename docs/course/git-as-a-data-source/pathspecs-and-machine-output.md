# Pathspecs and machine output

## The concept

A program hands git paths and parses what git prints back. A Next.js route named `app/[id].tsx`, or a file named `café.py`, breaks both directions.

Git's command line and output are made for a person at a terminal. A path after `--` is a *pathspec*, and a pathspec is a pattern, not a filename: `*`, `?` and `[...]` are wildcards, as in a shell glob ([gitglossary § pathspec](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-pathspec)). Output is one record per line, with "unusual" names quoted ([git-diff § -z](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt--z)). In a scratch repo holding `app/[id].tsx`, `app/i.tsx`, `app/d.tsx` and `app/page.tsx`:

```
$ git ls-files -- 'app/[id].tsx'
app/[id].tsx
app/d.tsx
app/i.tsx
```

Asked about one file, git answered for three: it read `[id]` as "one `i` or one `d`".

**Paths in: prefix every path with `:(top,literal)`.** A *magic word*, written `:(word)` before the pattern, changes how it matches (same section). `literal` makes wildcards plain characters; `top` counts the path from the repo root, not from the folder the command runs in. Run from inside `app/`, the root-relative path alone matches nothing; with both words it matches the one file:

```
$ cd app
$ git ls-files -- 'app/[id].tsx'
$ git ls-files -- ':(top,literal)app/[id].tsx'
[id].tsx
```

**Records out: ask for `-z`.** A newline cannot end a record when a commit body spans lines and a file name can hold one, and a quoted name is not the real name. `-z` prints real names and ends each record with NUL, the byte `\0` ([git-log § -z](https://git-scm.com/docs/git-log#Documentation/git-log.txt--z)). No path and no commit message can hold NUL: `git commit` refuses one with "a NUL byte in commit log message not allowed". In a scratch repo holding `café.py` and a file named `a`, a newline, then `b.py`:

```
$ git ls-tree -r --name-only HEAD
"a\nb.py"
"caf\303\251.py"
$ git ls-tree -r --name-only -z HEAD | od -c | head -1
0000000    a  \n   b   .   p   y  \0   c   a   f   é  **   .   p   y  \0
```

Without `-z`, the first name came back quoted with an escape; with it, each name is its real bytes up to `\0`.

This repo passes every path as `:(top,literal)` (`6c3f50b:learning_curve/code.py:L130`) and splits `git log -z` on NUL, one whole commit per item (`6c3f50b:learning_curve/code.py:L135`).

## In this repo

### Map

| Code | Paths in | Records out |
|---|---|---|
| `history` | each path as `:(top,literal)<path>` (`6c3f50b:learning_curve/code.py:L129-130`) | `git log -z`, split on `\0`, one commit each (`6c3f50b:learning_curve/code.py:L128-135`) |
| `diff_since` | old and new path as `:(top,literal)<path>` (`6c3f50b:learning_curve/code.py:L52-53`) | `--name-status -z`, split on `\0` into status, old path, new path (`6c3f50b:learning_curve/code.py:L49-50`) |

Both take paths the repo did not choose: `history` gets an area's paths from the tree, and `diff_since` gets a path from a note's code ref. `top` matters because a ref's path is relative to the repo root, while git would otherwise read a pathspec relative to the current directory.

### Traced flow: `code history learning_curve/code.py`

1. `main` resolves `--rev` to one SHA (see [Reading a commit](reading-a-commit.md)) and calls `history` with the paths (`6c3f50b:learning_curve/code.py:L272-274`).
2. `history` runs `git log` up to that SHA, each path made literal and root-relative (`6c3f50b:learning_curve/code.py:L128-130`):

   ```
   ["git", "-C", str(root), "log", "-z", "--format=%h %as %s%n%b", sha, "--"]
   + [f":(top,literal){p}" for p in paths],
   ```

   The format prints the short hash, the author date, the subject, a newline, then the body.
3. It splits the output on `\0` and drops the empty tail, so each list item is one whole commit, body included (`6c3f50b:learning_curve/code.py:L135`).
4. No commit touching the paths raises `ValueError`, printed as a JSON error on `paths` (`6c3f50b:learning_curve/code.py:L136-137`, `6c3f50b:learning_curve/code.py:L275-276`).

Two tests pin each half. One commits a body `why a` under the subject `first a` and asserts the body comes back with its commit, while a commit to another directory stays out (`6c3f50b:tests/test_code.py:L225-233`). The other commits `app/i.py` next to `app/[id].py` and asserts the diff of `app/[id].py` never mentions it (`6c3f50b:tests/test_code.py:L204-211`); commit `8499bd0` states the `[id].tsx` case.

## Footnotes

- `diff_since` reads the `-z` rename list in threes, `renames[1::3]` and `renames[2::3]`, because `--name-status -z` prints status, old path and new path as three NUL-ended fields (`6c3f50b:learning_curve/code.py:L50`).
- `tree` runs `ls-tree --name-only` without `-z` (`6c3f50b:learning_curve/code.py:L88-93`), so at this commit a non-ASCII path such as `café.py` prints quoted, and `code files` then rejects the quoted name.

## Sources

- [gitglossary § pathspec](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-pathspec), accessed 2026-12-24
- [git-log § -z](https://git-scm.com/docs/git-log#Documentation/git-log.txt--z), accessed 2026-12-24
- [git-diff § -z](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt--z), accessed 2026-12-24
