# Citing code at a commit

## The concept

A citation to a file and a line points at whatever that line holds when someone reads it. An edit above the line shifts it, and the citation now points at other code, with no error. Grounding a claim in code needs a pointer that cannot drift.

### What a pinned reference is

A pinned reference names an immutable snapshot, a commit's SHA, plus a path and a line range inside it. A commit's SHA is a hash of its content, so the same SHA and path always give the same bytes (how git stores this is in [Reading a commit](../git-as-a-data-source/reading-a-commit.md)). It has five stages:

1. **Resolve.** Turn the moving name being read, such as `HEAD` or a branch, into a SHA once: `git rev-parse --short 'HEAD^{commit}'`.
2. **Read and number.** Read the file at that SHA, `git cat-file blob <sha>:<path>`, and number its lines from that read.
3. **Cite.** Write the SHA, the path and the line range together as one reference.
4. **Check.** Confirm the file exists at that SHA and the range fits inside it.
5. **Review drift.** Later, diff the cited file from the SHA to the current commit. If it changed, decide whether the claim still holds, and re-cite at the new commit.

In a scratch repo, `calc.py` is committed, and its line 2 is cited at that commit. Then a line is added at the top and committed:

```
$ git rev-parse --short 'HEAD^{commit}'
4bb9ff6
$ printf 'import math\ndef total(xs):\n    return math.fsum(xs)\n' > calc.py; git commit -qam second
$ sed -n 2p calc.py
def total(xs):
$ git cat-file blob 4bb9ff6:calc.py | sed -n 2p
    return sum(xs)
```

Line 2 of the working file is now the `def`; line 2 at commit `4bb9ff6` is still the `return` the citation meant. A pinned reference to a path that is not in that commit fails at once:

```
$ git cat-file blob 4bb9ff6:util.py; echo "exit $?"
fatal: path 'util.py' does not exist in '4bb9ff6'
exit 128
```

**What a branch link does not do.** A GitHub link such as `.../blob/main/README.md` shows the file at the head of `main`, and "the file contents might not be the same when someone looks at it later" ([Getting permanent links to files § File views show the latest version on a branch](https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files#file-views-show-the-latest-version-on-a-branch)). A permalink puts a commit ID in place of `main`, and "the file content will not change" ([§ Press Y to permalink to a file in a specific commit](https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files#press-y-to-permalink-to-a-file-in-a-specific-commit)). A pinned reference is that permalink, with a line range.

### Rules

**Resolve once, and cite only committed code.** A program that reads "the file at `HEAD`" twice can read two commits if a commit lands in between; resolved once, every citation from one run names the same SHA. Uncommitted edits have no SHA, so they cannot be cited: `git status --porcelain` printing ` M calc.py` means commit first.

**Check against the snapshot, not the working tree.** The file at the SHA decides whether a reference is valid. `util.py` may exist in the working tree today; at `4bb9ff6` it does not, and `cat-file` exits 128. The line range is checked against the same read: `git cat-file blob 4bb9ff6:calc.py | wc -l` prints `2`, so a range ending at line 3 fails.

**Pinning trades drift for staleness, so plan the review.** A pinned reference never points at the wrong lines, but once the file changes it shows old code. `git diff 4bb9ff6 HEAD -- calc.py` lists what changed since the citation:

```
@@ -1,2 +1,3 @@
+import math
 def total(xs):
-    return sum(xs)
+    return math.fsum(xs)
```

The cited line changed from `sum` to `math.fsum`; whether the claim still holds is a judgment, not a check.

**Re-find a cited block by its content, not by shifting its line numbers.** Adding the offset one hunk shows misses every other hunk above the block, and a diff of a real file often has several. Search the new file for the code itself: `grep -n 'return' calc.py` prints `3:    return math.fsum(xs)`, and the new reference cites line 3 at the new commit.

## In this repo

Every code citation in a note or a course opening is pinned, as `<sha>:<path>:L<n>` or `L<n>-<m>`, like a GitHub permalink. Decision: **pin a code ref to a commit** ([ADR 0090](../../decisions/0090-pin-a-code-ref-to-a-commit.md)). A working-tree `path` plus line is shorter and shows current code, but any edit above the range shifts what it cites without an error. Pinned, the ref always shows the lines it meant, at the cost of showing old code once the file changes.

### Map

| Piece | Code | Job |
|---|---|---|
| Resolve | `code.main` (`6c3f50b:learning_curve/code.py:L261-270`) | `rev-parse --short <rev>^{commit}`, once per run. |
| Read | `blob_lines` (`6c3f50b:learning_curve/code.py:L19-30`) | `git cat-file blob <sha>:<path>`; None if no such file. |
| Number | `files` (`6c3f50b:learning_curve/code.py:L96-116`) | A `<sha>:<path>` header, then `L<n> <text>` per line. |
| Check | `check_code_ref_exists` (`6c3f50b:learning_curve/models.py:L83-99`), `code_context` (`6c3f50b:learning_curve/code.py:L67-80`) | The file exists at that commit and the range is inside it. |
| Check prose | `refs` (`6c3f50b:learning_curve/code.py:L162-174`) | Runs the same check on every ref in a Markdown file. |
| Review drift | `drift` (`6c3f50b:learning_curve/code.py:L177-200`) | Each cited file that changed since its ref's commit, with the diff. |

### Traced flow: from `code files` to a drift review

1. **Resolve.** `main` resolves `--rev` once (`6c3f50b:learning_curve/code.py:L261-270`):

   ```
   # resolve once, so every header cites the same commit even if HEAD moves mid-run
   rev = subprocess.run(
       ["git", "-C", str(args.root), "rev-parse", "--short", f"{args.rev}^{{commit}}"],
       ...
   ```

2. **Read and number.** `files` reads each path with `blob_lines` and prints its lines numbered from 1 under a `<sha>:<path>` header (`6c3f50b:learning_curve/code.py:L104-112`). `blob_lines` is "the single source of line numbers for both the digest and the code-ref check" (`6c3f50b:learning_curve/code.py:L19-23`), so the lines a model reads and the lines a check counts cannot disagree.

3. **Cite.** The header plus a line number is the ref (`6c3f50b:learning_curve/code.py:L97-99`): the model copies a label it read, never a number it counted.

4. **Check.** When a note is written, or `code refs` runs on an opening, `check_code_ref_exists` calls `line_count` from the validation context (`6c3f50b:learning_curve/models.py:L90-98`), which calls `blob_lines` again for the ref's commit and path (`6c3f50b:learning_curve/code.py:L74-78`). A missing file or a line past the end is an error that goes back through [Validate, then retry](validate-then-retry.md).

5. **Review drift.** `code drift <note>` prints each cited file that changed since its ref's commit, with the diff (`6c3f50b:learning_curve/code.py:L177-200`); renames are followed, as [History and renames](../git-as-a-data-source/history-and-renames.md) explains. The drift skill re-cites each block by finding it by content at `HEAD`, never by shifting old line numbers (`6c3f50b:skills/drift/SKILL.md:L30`), and refuses to run with uncommitted edits (`6c3f50b:skills/drift/SKILL.md:L18`). Decision: **code gathers, the model judges** ([ADR 0092](../../decisions/0092-drift-review-code-gathers-the-diff-the-model-judges-the-less.md)). Code lists the notes whose cited file changed, with the diff; the model rules whether the lesson is unchanged, changed or gone. A rename keeps the lesson and a deleted feature ends it, and only judgment tells them apart.

Notes: [A line citation pins a version that cannot move; drift is checked against HEAD](../../concepts/a-line-citation-needs-a-source-that-has-stopped-changing.md), [Re-find a cited block by its content, not by shifting its line numbers](../../concepts/re-find-a-cited-block-by-its-content-not-by-shifting-its-lin.md), [Two tools that number the same lines must share one line splitter](../../concepts/two-tools-that-number-the-same-lines-must-share-one-line-spl.md)

## Footnotes

- `_REF_CANDIDATE` is looser than the ref format on purpose (`6c3f50b:learning_curve/code.py:L152-159`): it catches malformed refs, such as `HEAD` in place of a SHA, so `Source` rejects them loudly instead of skipping them.
- The code-ref pattern needs a SHA of 7 or more characters and no colons or newlines in the path (`6c3f50b:learning_curve/models.py:L26-27`).

## Sources

- [Getting permanent links to files § File views show the latest version on a branch](https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files#file-views-show-the-latest-version-on-a-branch), accessed 2026-12-27
- [Getting permanent links to files § Press Y to permalink to a file in a specific commit](https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files#press-y-to-permalink-to-a-file-in-a-specific-commit), accessed 2026-12-27
