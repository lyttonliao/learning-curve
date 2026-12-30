# Reading a commit

## The concept

A program that reads code, to cite it, diff it or index it, needs to read a file as it was at a moment, not as it is on disk now. The working tree changes with every edit and checkout; a reference to "line 48 of `app.py`" is true only until someone saves.

### What a commit is

Git is a content-addressable store: a key-value database whose key for each object is a hash of a short header (the object's type and size) followed by its content, SHA-1 in a default repo ([Pro Git § Git Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_objects), [§ Object Storage](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_object_storage)). That key is the object's *SHA*. Reading a file at a commit has four stages:

1. **Store.** `git commit` writes three kinds of object. A *blob* holds one file's bytes, with no name. A *tree* lists one folder: for each entry a mode, a type, a name and the SHA of a blob or subtree ([Pro Git § Tree Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_tree_objects)). A *commit* holds the SHA of the root tree, the SHAs of its parent commits, author, committer and message ([Pro Git § Commit Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_git_commit_objects)). An object never changes after it is written.
2. **Name.** A *ref* is a file that holds a commit's SHA under a readable name: a branch is `refs/heads/<name>` ([Pro Git § Git References](https://git-scm.com/book/en/v2/Git-Internals-Git-References#_git_refs)). `HEAD` is usually a *symbolic ref*, a ref that names another ref, the current branch ([Pro Git § The HEAD](https://git-scm.com/book/en/v2/Git-Internals-Git-References#ref_the_ref)). A new commit moves the branch to point at it.
3. **Resolve.** `git rev-parse <rev>` turns any revision expression, such as a branch, `HEAD~2` or a short SHA, into the SHA it names ([gitrevisions § Specifying revisions](https://git-scm.com/docs/gitrevisions#SPECIFYING_REVISIONS)).
4. **Read.** `<rev>:<path>` walks from the commit's tree down the path and names the blob or tree it reaches ([gitrevisions § `<rev>:<path>`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revpathegHEADREADMEmasterREADME)). `git cat-file` prints an object.

In a scratch repo with one commit holding `README.md` and `src/app.py`, each stage can be read directly:

```
$ git cat-file -p HEAD
tree 041282dad4487fe1c4cb7946ff3081db0a149dd1
author Ada <ada@example.com> 1798365600 +0000
committer Ada <ada@example.com> 1798365600 +0000

Add app
$ git cat-file -p 'HEAD^{tree}'
100644 blob fc72a5c1094e203eefcd1c710f060957ebbbaac4	README.md
040000 tree d5ae967794bc7bba599346c9e7371cd2864b3117	src
$ cat .git/HEAD .git/refs/heads/main
ref: refs/heads/main
07f1d064c7ff6f1a14b38d97d4d0fc313c8e5625
$ git cat-file blob HEAD:src/app.py
def main():
    return 1
```

`HEAD` named `main`, `main` named a commit, the commit named a tree, and the path led through `src` to a blob. A path the commit does not hold fails, with a nonzero exit:

```
$ git cat-file blob HEAD:src/main.py; echo "exit $?"
fatal: path 'src/main.py' does not exist in 'HEAD'
exit 128
```

**What reading the working tree does not do.** `cat src/app.py` reads whatever is on disk: after an uncommitted edit it prints `return 2` while `git cat-file blob HEAD:src/app.py` still prints `return 1`. The disk has one current version and no name for any other; a commit is a name for one exact version that no later edit can change.

### Rules

**Same bytes, same SHA.** The SHA is computed from content, so two files with equal bytes are one blob, and a SHA seen once means the same bytes forever. A copy of `src/app.py` hashes to the blob already in the commit:

```
$ git hash-object src/copy.py
b3eb7257065e6a12459eeed33fe3c9f7a4a8c0f2
$ git rev-parse HEAD:src/app.py
b3eb7257065e6a12459eeed33fe3c9f7a4a8c0f2
```

**A ref moves, so resolve it to a SHA once.** A program that reads "the file at `HEAD`" twice can read two commits if a commit lands in between:

```
$ git rev-parse --short HEAD
07f1d06
$ git commit -q --allow-empty -m next
$ git rev-parse --short HEAD
1e80c43
```

Resolve at the start, then pass the SHA. Add `^{commit}` to demand a commit: `<rev>^{<type>}` peels the object to that type and fails if it cannot ([gitrevisions § `<rev>^{<type>}`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revtypeegv0998commit)):

```
$ git rev-parse --short 'HEAD:src^{commit}'; echo "exit $?"
fatal: Needed a single revision
exit 128
```

**`<rev>:<path>` can reach a tree, so read with a command that checks the type.** Nothing in the path says file or folder; only the object it reaches does. Git splits its commands in two ([Pro Git § Plumbing and Porcelain](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain#_plumbing_porcelain)): *porcelain*, made for people, such as `git show`, and *plumbing*, made for scripts, such as `git cat-file` ([git § Low-level commands (plumbing)](https://git-scm.com/docs/git#_low_level_commands_plumbing)). `git show` prints any object, a folder as a list of names ([git-show § Description](https://git-scm.com/docs/git-show#_description)); `git cat-file blob` takes the type you expect and fails on any other ([git-cat-file § `<type>`](https://git-scm.com/docs/git-cat-file#Documentation/git-cat-file.txt-type)):

```
$ git show HEAD:src; echo "exit $?"
tree HEAD:src

app.py
exit 0
$ git cat-file blob HEAD:src; echo "exit $?"
fatal: git cat-file HEAD:src: bad file
exit 128
```

A program that checks only `git show`'s exit status reads a folder listing as a file.

## In this repo

The `code` CLI prints files at a commit so a model can cite their lines, and later checks every citation against the same commit. Its one convention: resolve `--rev` once per run, and read every file through one function, `blob_lines`, which uses `cat-file blob` (`6c3f50b:learning_curve/code.py:L19-30`).

### Map

| Code | Job |
|---|---|
| `main`, rev resolution | Turns `--rev` into one short SHA, once per run (`6c3f50b:learning_curve/code.py:L261-270`) |
| `blob_lines` | The one reader of file contents at a commit; None for a tree or a missing path (`6c3f50b:learning_curve/code.py:L19-30`) |
| `files` | Prints each blob under a `<sha>:<path>` header with `L<n>` lines, so every line it shows is a citable code ref (`6c3f50b:learning_curve/code.py:L96-116`) |
| `code_context` | Gives the code-ref check a `line_count` built on the same `blob_lines` (`6c3f50b:learning_curve/code.py:L67-80`) |

`files` and the check share `blob_lines` on purpose: its docstring calls it "the single source of line numbers for both the digest and the code-ref check" (`6c3f50b:learning_curve/code.py:L20-22`). If they counted lines two ways, a ref the digest printed could fail the check.

### Traced flow: `code --rev HEAD files learning_curve/code.py`

1. **Name.** `main` reads `--rev`, default `HEAD` (`6c3f50b:learning_curve/code.py:L239`).
2. **Resolve.** It turns the name into a SHA once, before any read (`6c3f50b:learning_curve/code.py:L261-266`):

   ```
   # resolve once, so every header cites the same commit even if HEAD moves mid-run
   rev = subprocess.run(
       ["git", "-C", str(args.root), "rev-parse", "--short", f"{args.rev}^{{commit}}"],
   ```

   `--short` is `--verify` that prints a unique prefix ([git-rev-parse § --short](https://git-scm.com/docs/git-rev-parse#Documentation/git-rev-parse.txt---shortlength)). A revision that does not name a commit returns 1 with a JSON error on `--rev` (`6c3f50b:learning_curve/code.py:L268-269`); a test passes the tree `HEAD:d` and asserts exactly that (`6c3f50b:tests/test_code.py:L82-85`).
3. **Read.** `files` calls `blob_lines` for each path with that SHA (`6c3f50b:learning_curve/code.py:L105-106`). `blob_lines` runs `git cat-file blob <sha>:<path>` with `check=False` and maps a nonzero exit to None (`6c3f50b:learning_curve/code.py:L24-30`). The comment on it names the trap: "cat-file blob, not show: show prints a directory listing for a tree and exits 0".
4. **Report.** `files` turns None into "does not exist at" (`6c3f50b:learning_curve/code.py:L107-108`), so a directory or a typo fails loudly, and prints the rest under a `<sha>:<path>` header (`6c3f50b:learning_curve/code.py:L111-112`).
5. **Read again, later.** The model cites that header plus a line number. `code refs` asks `line_count(sha, path)` for the same pair and gets the same answer, because the SHA names the same blob: a test asserts 3 lines for a file, None for a missing path and None for the directory `d` (`6c3f50b:tests/test_code.py:L33-38`).

The pinned SHA is [ADR 0090](../../decisions/0090-pin-a-code-ref-to-a-commit.md). The problem: the cited file keeps changing after a note is written. The options: a working-tree ref `<path>:L<n>`, short but shifted by any edit above the range, or a ref pinned to a commit, like a GitHub permalink. The choice: pinned, at the cost of showing old code once the file changes, which drift review pays for (see [History and renames](history-and-renames.md)).

Notes: [Resolve a revision to one commit SHA before reading files at it](../../concepts/resolve-a-revision-to-one-commit-sha-before-reading-files-at.md), [Read a file at a commit with `git cat-file blob`, not `git show`](../../concepts/read-a-file-at-a-commit-with-git-cat-file-blob-not-git-show.md), [Two tools that number the same lines must share one line splitter](../../concepts/two-tools-that-number-the-same-lines-must-share-one-line-spl.md)

## Footnotes

- `blob_lines` splits `bytes`, not `str`: `str.splitlines` also splits on form feed `\x0c`, so the digest and the check would disagree on line numbers (`6c3f50b:tests/test_code.py:L46-50`).
- `files` rejects a blob with a NUL byte as binary, git's own heuristic (`6c3f50b:learning_curve/code.py:L109-110`).
- A short SHA is a prefix unique when printed. As a repo grows a prefix can become ambiguous, and a ref written with it would then fail to resolve; full SHAs avoid that at the cost of length.

## Sources

- [Pro Git § Git Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_objects), accessed 2026-12-27
- [Pro Git § Object Storage](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_object_storage), accessed 2026-12-27
- [Pro Git § Tree Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_tree_objects), accessed 2026-12-24
- [Pro Git § Commit Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_git_commit_objects), accessed 2026-12-27
- [Pro Git § Git References](https://git-scm.com/book/en/v2/Git-Internals-Git-References#_git_refs), accessed 2026-12-27
- [Pro Git § The HEAD](https://git-scm.com/book/en/v2/Git-Internals-Git-References#ref_the_ref), accessed 2026-12-27
- [gitrevisions § Specifying revisions](https://git-scm.com/docs/gitrevisions#SPECIFYING_REVISIONS), accessed 2026-12-27
- [gitrevisions § `<rev>:<path>`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revpathegHEADREADMEmasterREADME), accessed 2026-12-24
- [gitrevisions § `<rev>^{<type>}`](https://git-scm.com/docs/gitrevisions#Documentation/gitrevisions.txt-revtypeegv0998commit), accessed 2026-12-24
- [git-rev-parse § --short](https://git-scm.com/docs/git-rev-parse#Documentation/git-rev-parse.txt---shortlength), accessed 2026-12-24
- [Pro Git § Plumbing and Porcelain](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain#_plumbing_porcelain), accessed 2026-12-24
- [git § Low-level commands (plumbing)](https://git-scm.com/docs/git#_low_level_commands_plumbing), accessed 2026-12-24
- [git-show § Description](https://git-scm.com/docs/git-show#_description), accessed 2026-12-24
- [git-cat-file § `<type>`](https://git-scm.com/docs/git-cat-file#Documentation/git-cat-file.txt-type), accessed 2026-12-24
