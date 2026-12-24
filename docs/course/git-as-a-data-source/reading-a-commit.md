# Reading a commit

## The concept

A note cites line 48 of `learning_curve/code.py`, and a week later that line holds other code. A citation needs a name for the file that cannot change, and a read that fails when the name points at the wrong thing.

Git stores three kinds of object ([Pro Git § Tree Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_tree_objects)). A *blob* holds one file's contents. A *tree* lists a folder: names, each pointing at a blob or another tree. A *commit* points at one tree, the whole project, plus author, date and message. Each object is named by a hash of its contents, its *SHA*, so the same SHA always means the same bytes. `<sha>:<path>` walks from a commit down its trees, and where the walk stops decides what it names:

```
$ git cat-file -t 6c3f50b
commit
$ git cat-file -t 6c3f50b:learning_curve
tree
$ git cat-file -t 6c3f50b:learning_curve/code.py
blob
```

One syntax reached all three kinds. Nothing in `6c3f50b:learning_curve` says it is a folder; only the object it reaches does.

**Names: resolve a moving name to a SHA once.** `HEAD`, a branch or a tag points at a commit and moves with every new commit, so a program that reads "the file at `HEAD`" twice can read two commits. `rev-parse` with `^{commit}` turns the name into a SHA and fails on anything that is not a commit ([gitrevisions § `<rev>^{<type>}`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revtypeegv0998commit)):

```
$ git rev-parse --short 'HEAD^{commit}'
c05b203
$ git rev-parse --short 'HEAD:learning_curve^{commit}'; echo "exit $?"
fatal: Needed a single revision
exit 128
```

**Path: read a file with a command that checks the type.** `<sha>:<path>` names "the blob or tree at the given path" ([gitrevisions § `<rev>:<path>`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revpathegHEADREADMEmasterREADME)). Git has two kinds of command ([Pro Git § Plumbing and Porcelain](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain#_plumbing_porcelain)): *porcelain*, made for people, such as `git show`, whose output may change between versions; and *plumbing*, made for scripts, such as `git cat-file`, whose output is meant to stay stable ([git § Low-level commands (plumbing)](https://git-scm.com/docs/git#_low_level_commands_plumbing)). `git show` prints whatever it is given, a folder listing included ([git-show § Description](https://git-scm.com/docs/git-show#_description)). `git cat-file blob` takes the type you expect and fails on any other ([git-cat-file § `<type>`](https://git-scm.com/docs/git-cat-file#Documentation/git-cat-file.txt-type)):

```
$ git show 6c3f50b:learning_curve | head -3; echo "exit ${pipestatus[1]}"
tree 6c3f50b:learning_curve

__init__.py
exit 0
$ git cat-file blob 6c3f50b:learning_curve; echo "exit $?"
fatal: git cat-file 6c3f50b:learning_curve: bad file
exit 128
```

A program that checks only `git show`'s exit status reads a folder listing as a file.

This repo resolves `--rev` once with `rev-parse` and `^{commit}` (`6c3f50b:learning_curve/code.py:L263`) and reads every file with `cat-file blob` (`6c3f50b:learning_curve/code.py:L26`).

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

- [Pro Git § Tree Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_tree_objects), accessed 2026-12-24
- [git-rev-parse § --short](https://git-scm.com/docs/git-rev-parse#Documentation/git-rev-parse.txt---shortlength), accessed 2026-12-24
- [gitrevisions § `<rev>^{<type>}`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revtypeegv0998commit), accessed 2026-12-24
- [gitrevisions § `<rev>:<path>`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revpathegHEADREADMEmasterREADME), accessed 2026-12-24
- [Pro Git § Plumbing and Porcelain](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain#_plumbing_porcelain), accessed 2026-12-24
- [git § Low-level commands (plumbing)](https://git-scm.com/docs/git#_low_level_commands_plumbing), accessed 2026-12-24
- [git-show § Description](https://git-scm.com/docs/git-show#_description), accessed 2026-12-24
- [git-cat-file § `<type>`](https://git-scm.com/docs/git-cat-file#Documentation/git-cat-file.txt-type), accessed 2026-12-24
