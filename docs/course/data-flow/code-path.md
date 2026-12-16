# Code path

From a commit to a note that cites its lines. `learning_curve/code.py` gives the model a view of the repo at one commit in which every line is citable; from there the path joins the session path at `notes`.

## Map

| Function | Job |
|---|---|
| `main` | The `tree`, `files` and `refs` subcommands. Resolves `--rev` to one short SHA first (`76ae644:learning_curve/code.py:L123-132`). |
| `tree` | Every tracked path at the commit, via `git ls-tree` (`76ae644:learning_curve/code.py:L44-51`). The model picks key files from it. |
| `files` | Each picked file under a `<sha>:<path>` header, its lines as `L<n> <text>`; rejects missing and binary files and output over 100,000 chars (`76ae644:learning_curve/code.py:L54-74`). |
| `blob_lines` | The lines of one file at one commit, via `git cat-file blob` (`76ae644:learning_curve/code.py:L17-28`). The single source of line numbers for the digest and the ref check. |
| `code_context` | Validation context: a `line_count(sha, path)` closure over `blob_lines` (`76ae644:learning_curve/code.py:L31-38`). |
| `refs` | Finds every candidate code ref in a Markdown text and validates each as a `Source` (`76ae644:learning_curve/code.py:L81-90`). |

## Traced flow: from digest to a written note

1. The skill checks `git status --porcelain` is empty: the digest reads committed code only, so an uncommitted edit cannot be cited.
2. `code tree` lists paths. The model picks key files; the tree is its whole input, so no language or framework is assumed.
3. `code files learning_curve/code.py` resolves `HEAD` to `76ae644` once, so every header in the run cites the same commit even if `HEAD` moves. `files` prints `76ae644:learning_curve/code.py` then `L1 ...`, `L2 ...` (`76ae644:learning_curve/code.py:L69-70`). Header plus line marker is the ref.
4. The model writes `.course/staged/code-<sha>-concepts.json`, citing `{"kind": "code", "ref": "76ae644:learning_curve/code.py:L17-28"}`, and runs `notes --check` without `--session`.
5. With no session, `notes` passes an empty marker set plus `code_context` (`76ae644:learning_curve/notes.py:L33-34`): any transcript ref fails, and each code ref's line count comes from `line_count`, which reads the same `blob_lines` that numbered the digest. The digest and the check cannot disagree on what `L28` is.
6. From here the session path takes over: plan every note, then write all or none.
7. Openings like this one are plain Markdown, so they skip `notes`. `code refs <file>` scans them and validates every ref as a `Source` with the same context.

## Footnotes

- `blob_lines` uses `git cat-file blob`, not `git show`: `show` prints a directory listing for a tree and exits 0 (`76ae644:learning_curve/code.py:L22`).
- `refs` scans loosely on purpose (`76ae644:learning_curve/code.py:L77-78`): any `word:path:L<n>` shape is a candidate, so a short SHA, the first line written as zero, `HEAD`, or a range missing its end reaches `Source` and fails loudly instead of being skipped.
- `files` calls a file binary if any line has a NUL byte, git's own heuristic (`76ae644:learning_curve/code.py:L67`).
