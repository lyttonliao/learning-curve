# Data flow

## Two paths, one writer

| Step | Session path | Code path |
|---|---|---|
| Capture | `SessionEnd` hook copies the transcript and queues it (`ca471b1:learning_curve/course.py:L179-199`) | None: the code is already in git |
| Snapshot | `.course/transcripts/<id>.jsonl` | A commit hash, resolved once per command (`ca471b1:learning_curve/code.py:L123-132`); the clean-tree rule keeps it fixed across a run |
| Citable view | `transcript.digest`: `L<n> <role>: <text>`, `n` the raw line (`ca471b1:learning_curve/transcript.py:L34-61`) | `code files`: `<sha>:<path>` then `L<n> <text>` (`ca471b1:learning_curve/code.py:L54-74`) |
| Model proposes | `/learning-curve` stages `<id>-concepts.json` and decisions | `/code-lessons` stages `code-<sha>-concepts.json` |
| Code checks | `notes --session <id>`: digest markers plus `code_context` | `notes` without `--session`: empty markers plus `code_context` (`ca471b1:learning_curve/notes.py:L32-35`) |
| Write | `concept.write_concept`, `adr.write_adr` | same |
| After | `course done <id>` drains the queue | None |

The paths meet at `notes`. Everything after the load is shared: the same models, the same pre-flight, the same writer.

## Traced flow: one session, end to end

1. **Capture** (chapter 1, Hooks). The session ends; the hook pipes the payload to `course session-end`. `session_end` returns unless `cwd` has `.course/`, copies the transcript, and appends one queue line (`ca471b1:learning_curve/course.py:L187-199`). Every failure is caught, logged and swallowed: fail open (`ca471b1:learning_curve/course.py:L220-229`).
2. **Order** (chapter 5, Check-then-act races). `/learning-curve` runs `course queue`, which dedupes and sorts by each session's first timestamp (`ca471b1:learning_curve/course.py:L163-165`).
3. **Digest** (chapter 2, Grounding). The skill runs `transcript <file>`. Each entry keeps its raw line number (`ca471b1:learning_curve/transcript.py:L60`):

   ```
   out.append(f"L{n} {entry['type']}: {_clip(text)}")
   ```

4. **Propose** (chapter 2, Structured output; chapter 7, Rubrics). The model writes concept JSON with sources such as `<session_id>:L<n>-<m>` and a rubric with reasons first.
5. **Check** (chapter 3, Validation context). `notes --check --session <id>` builds `{"markers": ..., "line_count": ...}` and validates the list (`ca471b1:learning_curve/notes.py:L32-35`). `session_markers` digests the transcript *again* (`ca471b1:learning_curve/cli.py:L62`): the function that numbered the lines is the one that checks them.
6. **Retry** (chapter 2, Validate then retry). Errors come back as JSON on stdout, exit 1. The model fixes from the digest or drops the note.
7. **Review**. The user confirms, edits or drops notes by category.
8. **Write** (chapter 5, All-or-nothing; Create-or-fail). `notes` plans every note, then writes each (`ca471b1:learning_curve/notes.py:L47-73`) with `'x'` or, for an update, `'w'` (`ca471b1:learning_curve/concept.py:L116`).
9. **Drain** (chapter 5, Append-only logs). `course done <id>` rewrites the queue without the session (`ca471b1:learning_curve/course.py:L168-176`).

The code path differs at steps 1-3: no hook and no queue. `/code-lessons` requires a clean tree, resolves `HEAD` to a commit, and reads files through `git cat-file blob` (chapter 2, Citing code at a commit). From step 5 it is the same path.

## Rules every input follows

Each rule was decided for one path; the other path has a counterpart:

| Rule | Decision | Code path |
|---|---|---|
| Capture at the event, process later in one batch | [ADR 0013](../../decisions/0013-queue-sessions-at-session-end-extract-later.md) | `/code-lessons` runs when the user starts it |
| Snapshot the input, never keep a pointer to something that can vanish | [ADR 0014](../../decisions/0014-copy-the-transcript-instead-of-storing-its-path.md): transcripts are deleted after 30 days by default | A ref pins a commit, not `HEAD` |
| Give the model a form with stable, citable positions | [ADR 0024](../../decisions/0024-extract-from-the-transcript-digest-not-a-summary.md) | `code files` numbers lines as in the blob |
| Read all of it, no retrieval | [ADR 0031](../../decisions/0031-read-the-whole-digest-for-extraction-no-rag-or-embeddings.md): retrieval-augmented generation (RAG) needs a query, and the important concepts are not known in advance | The model picks files from the tree, then reads each picked file whole: selection by structure, not retrieval |
| Join the existing writer through validation context, not a new flag | [ADR 0091](../../decisions/0091-make-session-optional-instead-of-adding-a-code-flag.md) | No `--code` flag on `notes` |
