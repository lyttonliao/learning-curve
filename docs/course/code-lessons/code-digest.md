# The code digest

`learning_curve/code.py` gives the model a view of the repo at one commit, in a form where every line is citable.

## Map

| Function | Job |
|---|---|
| `blob_lines` | The lines of one file at one commit, via `git cat-file blob` (`15a689c:learning_curve/code.py:L17-28`). The single source of line numbers for the digest and the ref check. |
| `code_context` | Builds the validation context: a `line_count(sha, path)` closure over `blob_lines` (`15a689c:learning_curve/code.py:L31-38`). |
| `tree` | Every tracked path at the commit, via `git ls-tree` (`15a689c:learning_curve/code.py:L44-51`). The model picks key files from it. |
| `files` | Each picked file under a `<sha>:<path>` header, its lines as `L<n> <text>`; rejects missing and binary files and output over 100,000 chars (`15a689c:learning_curve/code.py:L54-74`). |
| `refs` | Finds every candidate code ref in a Markdown text and validates each as a `Source` (`15a689c:learning_curve/code.py:L77-90`). |
| `main` | The `tree`, `files` and `refs` subcommands; resolves `--rev` to one short SHA first (`15a689c:learning_curve/code.py:L109-118`). |

## Traced flow: from digest to a checked citation

1. The skill runs `code files learning_curve/code.py`. `main` resolves `HEAD` to `15a689c` once, so every header in the run cites the same commit even if `HEAD` moves.
2. `files` calls `blob_lines`, which splits the file's bytes into lines, and prints `15a689c:learning_curve/code.py` followed by `L1 ...`, `L2 ...` (`15a689c:learning_curve/code.py:L69-70`). Header plus line marker is the ref.
3. The model writes a note or an opening citing `15a689c:learning_curve/code.py:L17-28`.
4. Before anything is kept, `code refs` (for an opening) or `notes --check` (for a note) validates the ref. The line count comes from `line_count`, which reads the same `blob_lines` that numbered the digest, so the digest and the check cannot disagree on what `L28` is.

`refs` scans loosely on purpose (`15a689c:learning_curve/code.py:L78`): any `word:path:L<n>` shape is a candidate, so a short SHA, `L0`, `HEAD` or a dangling `L20-` reaches `Source` and fails loudly instead of being skipped.

## Leads into

- [Validation context passes outside state to a validator](../../concepts/validation-context-passes-outside-state-to-a-validator.md)
- [Lessons in code nobody discussed never reach a transcript](../../concepts/lessons-in-code-nobody-discussed-never-reach-a-transcript.md)
