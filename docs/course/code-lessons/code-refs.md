# Checking a code ref

`Source` in `learning_curve/models.py` is the one place that decides whether a ref is valid. Notes load it through Pydantic; openings reach it through `code refs`. Both pass the same `code_context`, so they enforce the same rules.

## Map

| Piece | Job |
|---|---|
| `_REF_PATTERNS["code"]` | The strict shape: 7 to 40 hex digits, a path with no colon or space, `L` and a line from 1, an optional `-<end>` (`15a689c:learning_curve/models.py:L27`). Named groups `start` and `end` feed the range check. |
| `check_ref_matches_kind` | Full-matches the ref against its kind's pattern and rejects a reversed range such as `L9-3` (`15a689c:learning_curve/models.py:L52-61`). |
| `check_code_ref_exists` | Reads `line_count` from the validation context; rejects a file missing at the commit, or a range past the end of the file (`15a689c:learning_curve/models.py:L80-96`). Skipped without a context, so every CLI that loads a code ref must pass one. |

## Traced flow: `notes --check` on a code-only note

1. `notes` builds its context as `{**code_context(args.root), **markers}` and loads the payload with it (`15a689c:learning_curve/notes.py:L34-35`). Without `--session`, `markers` is empty (ADR 0091).
2. A note cites `learning_curve/code.py` at `15a689c` with line `L999`. `check_ref_matches_kind` passes: the shape is right.
3. `check_code_ref_exists` splits the ref into `15a689c`, `learning_curve/code.py` and `L999`, calls `line_count`, gets 138, and raises `has only 138 lines at 15a689c` (`15a689c:learning_curve/models.py:L90-95`).
4. The error comes back as JSON and the CLI exits 1, so nothing is written.

The checks run in order, and the second relies on the first: `split(":")` is safe only because the pattern already guaranteed exactly two colons (`15a689c:learning_curve/models.py:L90`).

## Leads into

- [Regex dispatch table with fullmatch](../../concepts/regex-dispatch-table-with-fullmatch.md)
- [A check that skips without context must fail closed at the CLI](../../concepts/a-check-that-skips-without-context-must-fail-closed-at-the-c.md)
- [Validation context passes outside state to a validator](../../concepts/validation-context-passes-outside-state-to-a-validator.md)
