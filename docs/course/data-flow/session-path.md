# Session path

From a session ending to a note on disk and back into the course list.

## Map

| Step | Code | Job |
|---|---|---|
| Hook | `hooks/hooks.json` (`76ae644:hooks/hooks.json:L8`) | On `SessionEnd`, runs `course session-end` and appends its stderr to `~/.learning-curve/hook.log`. |
| Capture | `course.session_end` (`76ae644:learning_curve/course.py:L178-198`) | Copies the transcript into `.course/transcripts/<id>.jsonl` and appends one queue line, once per session. |
| Queue | `course.pending` (`76ae644:learning_curve/course.py:L155-164`) | `course queue`: queued ids, ordered by each session's first timestamp. |
| Digest | `transcript.digest` (`76ae644:learning_curve/transcript.py:L34-61`) | One `L<n> <role>: <text>` entry per user or assistant message, `n` being the transcript's raw line number. |
| Citation context | `cli.session_markers` (`76ae644:learning_curve/cli.py:L50-64`) | Re-digests the session and returns the set of valid `L<n>` markers as validation context. |
| Load | `cli.load` (`76ae644:learning_curve/cli.py:L32-47`) | Reads the staged JSON and validates it with Pydantic, every failure turned into one JSON error shape. |
| Write notes | `notes.main` (`76ae644:learning_curve/notes.py:L16-73`) | Validates the list, checks every target path, then writes every note or none. |
| Write decisions | `adr.main` (`76ae644:learning_curve/adr.py:L90-113`) | Same load, then one numbered ADR file. |
| Render | `concept.write_concept` (`76ae644:learning_curve/concept.py:L107-118`) | Markdown note with JSON-valued frontmatter in `docs/concepts/`. |
| Drain | `course.done` (`76ae644:learning_curve/course.py:L167-175`) | Removes written sessions from the queue. |
| Read back | `course.outline` (`76ae644:learning_curve/course.py:L45-75`) | `course list`: parses each note's frontmatter and orders notes by part, category and importance. |

## Traced flow: one session, end to end

1. The session ends. Claude Code pipes `{session_id, transcript_path, cwd, ...}` to the hook command, and `course.main` passes it to `session_end` (`76ae644:learning_curve/course.py:L219-228`).
2. `session_end` returns at once unless `cwd` has a `.course/` directory (`76ae644:learning_curve/course.py:L186-188`): a project opts in by running `course init`.
3. It copies the transcript (`76ae644:learning_curve/course.py:L190`) and appends `{"session_id", "ended_at"}` to `.course/staged/queue.jsonl`, unless the id is already queued (`76ae644:learning_curve/course.py:L191-198`). A resumed session re-copies its longer transcript but keeps one queue entry.
4. Later the user runs `/learning-curve`. `course queue` prints the ids oldest first; the skill runs `transcript .course/transcripts/<id>.jsonl` and reads the digest. Each entry keeps the raw line number (`76ae644:learning_curve/transcript.py:L60`), so `<session_id>:L<n>` points into the copied file.
5. The model writes `.course/staged/<id>-concepts.json` and runs `notes --check --session <id>`. `notes` builds the context from the session's markers plus `code_context` (`76ae644:learning_curve/notes.py:L33-35`), so every transcript ref must land on a digest entry.
6. On the real run, `notes` plans every note before writing any (`76ae644:learning_curve/notes.py:L47-60`), then writes them (`76ae644:learning_curve/notes.py:L65-70`). Decisions go through `adr --session <id>`, which shares `load_decision` with `validate`.
7. `course done <id>` drops the session from the queue. `course list` reads the notes back through `read_front` (`76ae644:learning_curve/course.py:L69`), the parser twin of `render_concept`.

Two rules hold across the whole path: the model never writes to `docs/`, and the digest that numbered the lines is the same function that checks them (step 5 re-digests rather than trusting the model's copy).

## Footnotes

- System reminders are stripped with a lazy `.*?` under `re.DOTALL`, so one regex removes each `<system-reminder>` block, newlines included (`76ae644:learning_curve/transcript.py:L11`).
- `course list` groups with `itertools.groupby`, which only merges adjacent keys; it works because `outline` already sorted by part and category (`76ae644:learning_curve/course.py:L234-235`).
