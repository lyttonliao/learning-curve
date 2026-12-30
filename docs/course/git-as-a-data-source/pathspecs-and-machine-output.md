# Pathspecs and machine output

## The concept

A program that runs git passes it paths and parses what it prints. Git's defaults are made for a person at a terminal, so a path can match files it does not name, and a name can come back changed. Both stay hidden until a repo holds an unusual name, such as a Next.js route `app/[id].tsx` or a file `café.py`.

### What a git call is

A call such as `git log <rev> -- <path>` goes through four stages:

1. **Separate.** Git reads revisions first, then paths. `--` marks where paths start; without it, git guesses, and errors out when an argument could be either ([gitcli § Description](https://git-scm.com/docs/gitcli#_description)).
2. **Match.** Each path after `--` is a *pathspec*: a pattern that limits the command to the paths it matches ([gitglossary § pathspec](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-pathspec)). The part up to the last slash is a folder prefix; the rest is matched with `fnmatch`, so `*`, `?` and `[...]` are wildcards. Whether the pattern counts from the current folder or the repo root depends on the command.
3. **Format.** Git prints one record per line by default, with "unusual" names quoted and escaped ([git-diff § -z](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt--z)). Many commands also offer a machine format: NUL-ended records with `-z`, a fixed field layout with `--format` or `--porcelain`.
4. **Split.** The program cuts the output into records and fields. It can only cut correctly if the separator never occurs inside a field.

In a scratch repo holding `app/[id].tsx`, `app/i.tsx`, `app/d.tsx`, `app/page.tsx` and `app/nested/form.tsx`, a folder prefix lists the folder, and `-z` ends each record with the byte `\0`:

```
$ git ls-files -- app/
app/[id].tsx
app/d.tsx
app/i.tsx
app/nested/form.tsx
app/page.tsx
$ git ls-files -z -- app/ | od -c | head -1
0000000    a   p   p   /   [   i   d   ]   .   t   s   x  \0   a   p   p
```

Asked for the one file `app/[id].tsx`, git answers for three: `[id]` is a pattern for "one `i` or one `d`".

```
$ git ls-files -- 'app/[id].tsx'
app/[id].tsx
app/d.tsx
app/i.tsx
```

**What an argument list does not do.** Passing a list to `subprocess.run`, with no shell, stops the shell from expanding `[id]`. It does not stop git: `subprocess.run(["git", "ls-files", "--", "app/[id].tsx"])` returns the same three paths. The shell's glob and git's pathspec are two separate expansions, and quoting protects only from the first ([gitcli § Description](https://git-scm.com/docs/gitcli#_description)).

### Rules

**Put `--` before paths that come from data.** gitcli advises it for any script that handles user input. With a file and a branch both named `main`, the bare name is refused:

```
$ git log --oneline main; echo "exit $?"
fatal: ambiguous argument 'main': both revision and filename
exit 128
$ git log --oneline -- main
2a68aac add main
```

**A pathspec is a pattern, so mark a filename `:(literal)`.** A pathspec that starts with `:(...)` carries *magic words* that change how it matches; `literal` makes wildcards plain characters ([gitglossary § literal](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-literal)). Note that a pathspec's `*` crosses slashes, unlike a shell's: `app/*.tsx` matches `app/nested/form.tsx` too.

```
$ git ls-files -- ':(literal)app/[id].tsx'
app/[id].tsx
```

**A pathspec may count from the current folder, so add `:(top)` for a root-relative path.** `top` matches from the root of the working tree wherever the command runs ([gitglossary § top](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-top)). Run from inside `app/`, the root-relative path alone matches nothing:

```
$ cd app
$ git ls-files -- 'app/[id].tsx'
$ git ls-files -- ':(top,literal)app/[id].tsx'
[id].tsx
```

**Default output quotes names, so ask for `-z`.** With `-z`, git does "not munge pathnames" and ends each field with NUL ([git-diff § -z](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt--z)); in `git log` it separates whole commits ([git-log § -z](https://git-scm.com/docs/git-log#Documentation/git-log.txt--z)). No path and no commit message can hold NUL, while both can hold a newline. With `café.py` and a file named `a`, newline, `b.py`:

```
$ git ls-tree -r --name-only HEAD | head -1
"a\nb.py"
$ git ls-tree -r --name-only -z HEAD | od -c | head -1
0000000    a  \n   b   .   p   y  \0   a   p   p   /   [   i   d   ]   .
```

The default view also printed `"caf\303\251.py"`: a quoted name is not the real name.

**Parse a format meant for scripts, not the default view.** The default view follows user config and may change; `git status --porcelain` "is guaranteed not to change in a backwards-incompatible way between Git versions or based on user configuration", and its paths are always root-relative ([git-status § Porcelain Format Version 1](https://git-scm.com/docs/git-status#_porcelain_format_version_1)). From `app/nested/`:

```
$ git status --short
 M ../page.tsx
?? ../../README
$ git status --porcelain
 M app/page.tsx
?? README
```

## In this repo

The `code` CLI passes git paths it did not choose, an area's paths from the tree or a path from a note's code ref, and splits what comes back. Its convention: every path goes in as `:(top,literal)<path>` after `--`, and every multi-line record comes out with `-z`.

### Map

| Code | Paths in | Records out |
|---|---|---|
| `history` | each path as `:(top,literal)<path>` (`6c3f50b:learning_curve/code.py:L129-130`) | `git log -z`, split on `\0`, one commit each (`6c3f50b:learning_curve/code.py:L128-135`) |
| `diff_since` | old and new path as `:(top,literal)<path>` (`6c3f50b:learning_curve/code.py:L52-53`) | `--name-status -z`, split on `\0` into status, old path, new path (`6c3f50b:learning_curve/code.py:L49-50`) |

`top` matters because a ref's path is relative to the repo root, while git would otherwise read a pathspec relative to the current directory.

### Traced flow: `code history learning_curve/code.py`

1. **Separate.** `main` resolves `--rev` to one SHA (see [Reading a commit](reading-a-commit.md)) and calls `history` with the paths (`6c3f50b:learning_curve/code.py:L272-274`). `history` puts the SHA before `--` and the paths after it (`6c3f50b:learning_curve/code.py:L129`).
2. **Match.** Each path is made literal and root-relative (`6c3f50b:learning_curve/code.py:L128-130`):

   ```
   ["git", "-C", str(root), "log", "-z", "--format=%h %as %s%n%b", sha, "--"]
   + [f":(top,literal){p}" for p in paths],
   ```

3. **Format.** `--format` prints the short hash, the author date, the subject, a newline, then the body; `-z` ends each commit with NUL.
4. **Split.** It splits the output on `\0` and drops the empty tail, so each list item is one whole commit, body included (`6c3f50b:learning_curve/code.py:L135`). No commit touching the paths raises `ValueError`, printed as a JSON error on `paths` (`6c3f50b:learning_curve/code.py:L136-137`, `6c3f50b:learning_curve/code.py:L275-276`).

Two tests pin each half. One commits a body `why a` under the subject `first a` and asserts the body comes back with its commit, while a commit to another directory stays out (`6c3f50b:tests/test_code.py:L225-233`). The other commits `app/i.py` next to `app/[id].py` and asserts the diff of `app/[id].py` never mentions it (`6c3f50b:tests/test_code.py:L204-211`); commit `8499bd0` states the `[id].tsx` case.

Notes: [A git pathspec is a glob unless marked `:(literal)`](../../concepts/a-git-pathspec-is-a-glob-unless-marked-literal.md), [Ask git for NUL-separated output when a field can hold a newline](../../concepts/ask-git-for-nul-separated-output-when-a-field-can-hold-a-new.md)

## Footnotes

- `diff_since` reads the `-z` rename list in threes, `renames[1::3]` and `renames[2::3]`, because `--name-status -z` prints status, old path and new path as three NUL-ended fields (`6c3f50b:learning_curve/code.py:L50`).
- `tree` runs `ls-tree --name-only` without `-z` (`6c3f50b:learning_curve/code.py:L88-93`), so at this commit a non-ASCII path such as `café.py` prints quoted, and `code files` then rejects the quoted name.
- `git commit` refuses a NUL in a message with "a NUL byte in commit log message not allowed", which is what makes NUL a safe commit separator.

## Sources

- [gitcli § Description](https://git-scm.com/docs/gitcli#_description), accessed 2026-12-27
- [gitglossary § pathspec](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-pathspec), accessed 2026-12-24
- [gitglossary § literal](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-literal), accessed 2026-12-27
- [gitglossary § top](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-top), accessed 2026-12-27
- [git-diff § -z](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt--z), accessed 2026-12-24
- [git-log § -z](https://git-scm.com/docs/git-log#Documentation/git-log.txt--z), accessed 2026-12-24
- [git-status § Porcelain Format Version 1](https://git-scm.com/docs/git-status#_porcelain_format_version_1), accessed 2026-12-27
