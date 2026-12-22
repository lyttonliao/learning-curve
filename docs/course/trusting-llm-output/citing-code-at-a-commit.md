# Citing code at a commit

## The concept

A citation to `path:line` points at whatever the file holds today. Edit a line above it and the citation silently points somewhere else. A citation to a commit does not move, because of how git stores history.

Git is "a content-addressable filesystem": a key-value store where the key is a SHA-1 hash of the content ([Pro Git § Git Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_objects)). Three object types matter here: a **blob** holds a file's bytes, a **tree** lists the blobs and trees of a directory, and a **commit** points at the top-level tree of a snapshot plus its author, date and message ([§ Commit Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_git_commit_objects)). Change one byte and the blob's hash changes, so its tree's hash changes, so the commit's hash changes. A commit hash therefore names one exact snapshot forever.

Git's revision syntax addresses into a snapshot ([gitrevisions § Specifying revisions](https://git-scm.com/docs/gitrevisions#_specifying_revisions)):

| Syntax | Names | Example |
|---|---|---|
| `<rev>:<path>` | The blob or tree at `path` in that commit | `de2a08d:learning_curve/code.py` |
| `<rev>^{commit}` | The commit `rev` resolves to, or an error | `HEAD^{commit}` |

Two commands read them. `git cat-file <type> <object>` prints an object's contents, and asks for a type, so `cat-file blob` on a tree fails ([git-cat-file § Options](https://git-scm.com/docs/git-cat-file#_options)). `git rev-parse --short` resolves a name to a unique abbreviated hash ([git-rev-parse § Options for objects](https://git-scm.com/docs/git-rev-parse#_options_for_objects)).

Example: `de2a08d:learning_curve/code.py:L17-28` cites `blob_lines` as it was at that commit. Later commits can rewrite the file; this ref still shows the same 12 lines.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Read one file at a commit | `code.blob_lines` (`de2a08d:learning_curve/code.py:L17-28`) | `git cat-file blob <sha>:<path>`; None if no such file. |
| Resolve the commit once | `code.main` (`de2a08d:learning_curve/code.py:L123-132`) | `rev-parse --short <rev>^{commit}`. |
| Print citable lines | `code.files` (`de2a08d:learning_curve/code.py:L54-74`) | A `<sha>:<path>` header, then `L<n> <text>` per line. |
| Check a ref | `Source.check_code_ref_exists` (`de2a08d:learning_curve/models.py:L83-99`), `code.refs` (`de2a08d:learning_curve/code.py:L77-90`) | The file exists at that commit and the lines are inside it. |

### Traced flow: from `code files` to a checked ref

1. The skill runs `code files learning_curve/code.py`. `main` resolves `HEAD` once (`de2a08d:learning_curve/code.py:L123-132`):

   ```
   # resolve once, so every header cites the same commit even if HEAD moves mid-run
   rev = subprocess.run(
       ["git", "-C", str(args.root), "rev-parse", "--short", f"{args.rev}^{{commit}}"],
       ...
   )
   ```

   `^{commit}` makes a name that is not a commit fail here, not later.

2. `blob_lines` reads the file at that commit (`de2a08d:learning_curve/code.py:L17-28`):

   ```
   # cat-file blob, not show: show prints a directory listing for a tree and exits 0
   blob = subprocess.run(
       ["git", "-C", str(root), "cat-file", "blob", f"{sha}:{path}"],
       capture_output=True,
       check=False,
   )
   return blob.stdout.splitlines() if blob.returncode == 0 else None
   ```

   It is the only source of line numbers, for both the digest and the check, so the two cannot disagree.

3. `files` prints a header and numbered lines (`de2a08d:learning_curve/code.py:L69-70`). The header plus a line number is the ref: `de2a08d:learning_curve/code.py` and `L17` give `de2a08d:learning_curve/code.py:L17`.

4. When an opening or note is checked, `check_code_ref_exists` calls `blob_lines` again, through the context's `line_count` (`de2a08d:learning_curve/code.py:L34-36`), for the ref's commit and path (`de2a08d:learning_curve/models.py:L93-98`), and rejects a missing file or a line past the end.

   Decision: **pin a code ref to a commit** ([ADR 0090](../../decisions/0090-pin-a-code-ref-to-a-commit.md)). A working-tree `path:L<n>` is shorter and shows current code, but any edit above the range shifts what it cites without an error. Pinned, the ref always shows the lines it meant, at the cost of showing old code once the file changes.

5. That cost is handled later, by a drift review. Decision: **code gathers, the model judges** ([ADR 0092](../../decisions/0092-drift-review-code-gathers-the-diff-the-model-judges-the-less.md)). Code lists notes whose cited file changed since the ref's commit, with the diff; the model rules whether the lesson is unchanged, changed or gone. A rename keeps the lesson; a deleted feature ends it, and only judgment tells them apart.

## Footnotes

- `_REF_CANDIDATE` is loose on purpose (`de2a08d:learning_curve/code.py:L77-78`): it catches malformed refs such as a `HEAD` in place of a hash, so `Source` rejects them loudly instead of skipping them.
- The code-ref pattern needs a 7+ character hash and no colons or spaces in the path (`de2a08d:learning_curve/models.py:L26-27`).

## Sources

- [Pro Git § Git Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_objects), accessed 2026-12-18
- [Pro Git § Commit Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects#_git_commit_objects), accessed 2026-12-18
- [gitrevisions § Specifying revisions](https://git-scm.com/docs/gitrevisions#_specifying_revisions), accessed 2026-12-18
- [git-cat-file § Options](https://git-scm.com/docs/git-cat-file#_options), accessed 2026-12-18
- [git-rev-parse § Options for objects](https://git-scm.com/docs/git-rev-parse#_options_for_objects), accessed 2026-12-18
