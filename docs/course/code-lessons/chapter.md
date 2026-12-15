# Code lessons

Some code was never discussed in a recorded session: finished projects, code written before the plugin, code the AI wrote unprompted. Its lessons never reach a transcript, so this chapter teaches from the committed code itself. The `code-lessons` skill reads the repo at one commit, extracts concept notes that cite the exact lines they come from, and opens each chapter and section with a walkthrough like this one.

## Decisions

- **Pin a code ref to a commit** ([ADR 0090](../../decisions/0090-pin-a-code-ref-to-a-commit.md)). A note cites code that keeps changing after the note is written. A working-tree ref (`<path>:L<n>`) is short, but any edit above the range silently shifts what it points at. Chosen: `<sha>:<path>:L<n>[-<m>]`, like a GitHub permalink, so the cited lines never move.
- **Make `--session` optional** ([ADR 0091](../../decisions/0091-make-session-optional-instead-of-adding-a-code-flag.md)). A code-only note has no session, but `notes` and `validate` required one. A `--code` flag would add a second mode and a rule for combining it with `--session`. Chosen: without `--session` the CLI passes an empty marker set, so code refs load and any transcript ref is rejected.
- **Drift review: code gathers, the model judges** ([ADR 0092](../../decisions/0092-drift-review-code-gathers-the-diff-the-model-judges-the-less.md)). A pinned ref goes stale when its file changes, but a diff alone does not say whether the lesson changed. Chosen: code lists notes whose cited file changed, with the diff; the model rules each lesson unchanged, changed or gone.
- **Open each chapter and section with a walkthrough** ([ADR 0093](../../decisions/0093-open-each-chapter-and-section-with-a-walkthrough-of-its-code.md)). Concepts and quizzes without first seeing how the code fits together teach out of order. Chosen: a chapter opens with the why, a section with the how, before its concepts.

## Modules

1. [`learning_curve/code.py`](code-digest.md): turns a commit into a line-numbered digest the model reads and cites, and checks the refs in an opening.
2. [`learning_curve/models.py`, `Source`](code-refs.md): decides whether a code ref is valid, for notes and openings alike.
