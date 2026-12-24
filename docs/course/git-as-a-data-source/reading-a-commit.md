# Reading a commit

## The concept

Git stores a project as three kinds of objects ([Pro Git § Tree Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_tree_objects)):

- a **blob** holds one file's contents;
- a **tree** is a directory listing: names, each pointing at a blob or at another tree;
- a **commit** points at one tree, the whole project as it was saved, plus the author, date and message.

Each object is named by a hash of its contents, its SHA. So a commit SHA always means the same files: `6c3f50b:learning_curve/code.py` holds the same lines forever.

**Names move, SHAs do not.** `HEAD`, a branch or a tag points at a commit, and moves when someone commits. A program that reads "the file at `HEAD`" twice can read two different commits. So turn the name into a SHA once, and use the SHA from then on:

```
$ git rev-parse --short 'HEAD^{commit}'
6c3f50b
$ git rev-parse --short 'HEAD:learning_curve^{commit}'
fatal: Needed a single revision
```

`^{commit}` means "this must be a commit": a tag is followed to its commit, and anything else, such as the directory `HEAD:learning_curve`, is an error ([gitrevisions § `<rev>^{<type>}`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revtypeegv0998commit)).

**`<sha>:<path>` can name a directory.** It names "the blob or tree at the given path" ([gitrevisions § `<rev>:<path>`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revpathegHEADREADMEmasterREADME)), so `6c3f50b:learning_curve` is a tree. Which command reads it then matters, and git has two kinds ([Pro Git § Plumbing and Porcelain](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain#_plumbing_porcelain)):

- **porcelain**: the commands people type, such as `git show` and `git log`. Their output is made to read well and may change between versions.
- **plumbing**: low-level commands built for scripts, such as `git cat-file` and `git rev-parse`. Their output is meant to stay stable ([git § Low-level commands (plumbing)](https://git-scm.com/docs/git#_low_level_commands_plumbing)).

`git show` prints whatever it is given, a directory listing included ([git-show § Description](https://git-scm.com/docs/git-show#_description)), and exits 0. `git cat-file blob` takes the type you expect and fails on anything else ([git-cat-file § `<type>`](https://git-scm.com/docs/git-cat-file#Documentation/git-cat-file.txt-type)):

```
$ git show 6c3f50b:learning_curve | head -3; echo "exit ${pipestatus[1]}"
tree 6c3f50b:learning_curve

__init__.py
exit 0
$ git cat-file blob 6c3f50b:learning_curve; echo "exit $?"
fatal: git cat-file 6c3f50b:learning_curve: bad file
exit 128
```

A program that checks only `git show`'s exit code reads a directory listing as a file.

This repo does both: it resolves `--rev` once with `rev-parse ... ^{commit}` (`6c3f50b:learning_curve/code.py:L263`) and reads every file with `cat-file blob` (`6c3f50b:learning_curve/code.py:L26`):

```
["git", "-C", str(root), "cat-file", "blob", f"{sha}:{path}"],
```

## In this repo

### Map

| Code | Job |
|---|---|
| `main`, rev resolution | Turns `--rev` into one short SHA, once per run (`6c3f50b:learning_curve/code.py:L261-270`) |
| `blob_lines` | The one reader of file contents at a commit; None for a tree or a missing path (`6c3f50b:learning_curve/code.py:L19-30`) |
| `files` | Prints each blob under a `<sha>:<path>` header with `L<n>` lines, so every line it shows is a citable code ref (`6c3f50b:learning_curve/code.py:L96-116`) |
| `code_context` | Gives the code-ref check a `line_count` built on the same `blob_lines` (`6c3f50b:learning_curve/code.py:L67-80`) |

`files` and the check share `blob_lines` on purpose: its docstring calls it "the single source of line numbers for both the digest and the code-ref check" (`6c3f50b:learning_curve/code.py:L20-22`). If they counted lines two ways, a ref the digest printed could fail the check.

### Traced flow: `code --rev HEAD files learning_curve/code.py`

1. `main` reads `--rev`, default `HEAD` (`6c3f50b:learning_curve/code.py:L239`).
2. It resolves the name once, before any read (`6c3f50b:learning_curve/code.py:L261-266`):

   ```
   # resolve once, so every header cites the same commit even if HEAD moves mid-run
   rev = subprocess.run(
       ["git", "-C", str(args.root), "rev-parse", "--short", f"{args.rev}^{{commit}}"],
   ```

   `--short` is `--verify` that prints a unique prefix ([git-rev-parse § --short](https://git-scm.com/docs/git-rev-parse#Documentation/git-rev-parse.txt---shortlength)). A revision that does not name a commit returns 1 with a JSON error on `--rev` (`6c3f50b:learning_curve/code.py:L268-269`); a test passes the tree `HEAD:d` and asserts exactly that (`6c3f50b:tests/test_code.py:L82-85`).
3. `files` calls `blob_lines` for each path with that SHA (`6c3f50b:learning_curve/code.py:L105-106`).
4. `blob_lines` runs `git cat-file blob <sha>:<path>` with `check=False` and maps a nonzero exit to None (`6c3f50b:learning_curve/code.py:L24-30`). The comment on it names the trap: "cat-file blob, not show: show prints a directory listing for a tree and exits 0".
5. `files` turns None into "does not exist at" (`6c3f50b:learning_curve/code.py:L107-108`), so a directory or a typo fails loudly, and prints the rest under a `<sha>:<path>` header (`6c3f50b:learning_curve/code.py:L111-112`).

The model cites that header plus a line number. Later, `code refs` asks `line_count(sha, path)` for the same pair and gets the same answer, because it reads the same blob: a test asserts 3 lines for a file, None for a missing path and None for the directory `d` (`6c3f50b:tests/test_code.py:L33-38`).

The pinned SHA is [ADR 0090](../../decisions/0090-pin-a-code-ref-to-a-commit.md). The problem: the cited file keeps changing after a note is written. The options: a working-tree ref `<path>:L<n>`, short but shifted by any edit above the range, or a ref pinned to a commit, like a GitHub permalink. The choice: pinned, at the cost of showing old code once the file changes, which drift review pays for (see [History and renames](history-and-renames.md)).

## Footnotes

- `blob_lines` splits `bytes`, not `str`: `str.splitlines` also splits on form feed `\x0c`, so the digest and the check would disagree on line numbers (`6c3f50b:tests/test_code.py:L46-50`).
- `files` rejects a blob with a NUL byte as binary, git's own heuristic (`6c3f50b:learning_curve/code.py:L109-110`).
- A short SHA is a prefix unique when printed. As a repo grows a prefix can become ambiguous, and a ref written with it would then fail to resolve; full SHAs avoid that at the cost of length.

## Sources

- [Pro Git § Tree Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_tree_objects), accessed 2026-12-23
- [git-rev-parse § --short](https://git-scm.com/docs/git-rev-parse#Documentation/git-rev-parse.txt---shortlength), accessed 2026-12-23
- [gitrevisions § `<rev>^{<type>}`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revtypeegv0998commit), accessed 2026-12-23
- [gitrevisions § `<rev>:<path>`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revpathegHEADREADMEmasterREADME), accessed 2026-12-23
- [Pro Git § Plumbing and Porcelain](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain#_plumbing_porcelain), accessed 2026-12-23
- [git § Low-level commands (plumbing)](https://git-scm.com/docs/git#_low_level_commands_plumbing), accessed 2026-12-23
- [git-show § Description](https://git-scm.com/docs/git-show#_description), accessed 2026-12-23
- [git-cat-file § `<type>`](https://git-scm.com/docs/git-cat-file#Documentation/git-cat-file.txt-type), accessed 2026-12-23
