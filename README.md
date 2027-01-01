# learning-curve

A Claude Code plugin that turns your project into a course. It records the design decisions you make as Architecture Decision Records (ADRs), and what you learn along the way as concept notes. It then builds chapters that teach the domains your code relies on and show how your project implements them. The goal: developers who build fast with AI keep the understanding they need to keep building.

Design: [`DESIGN.md`](DESIGN.md).

## Status

Phase 1 (code lessons) in progress. Working: session capture, decision and note extraction, note selection, and course openings built from code. Not built yet: quizzes, retests, spaced review.

## Requirements

- Claude Code
- [`uv`](https://docs.astral.sh/uv/): the plugin runs its Python CLI through `uv run --project ${CLAUDE_PLUGIN_ROOT}`, so the project you use it in needs no Python setup.

## Use

1. Clone the repo and install the plugin from it, then restart Claude Code:

   ```
   git clone https://github.com/lyttonliao/learning-curve.git
   claude plugin marketplace add ./learning-curve
   claude plugin install learning-curve@learning-curve
   ```

   `claude --plugin-dir <clone>` also loads it, but only for that one run: a session started or resumed without the flag is not captured.
2. In your project, opt in once: `uv run --project <clone> python -m learning_curve.course init --level <beginner|mid|senior>`. Without `.lc-course/`, the hook does nothing.
3. Work as usual. Each session end copies the transcript into `.lc-course/transcripts/` (gitignored) and queues it. No model call.
4. Run the skills when you choose:

| Skill | Does |
|---|---|
| `/learning-curve` | Turns queued sessions into ADRs (`.lc-course/docs/decisions/`) and concept notes (`.lc-course/docs/concepts/`), reviewed by category |
| `/code-lessons` | Builds course chapters from the committed code (`.lc-course/docs/course/`) |
| `/drift` | Re-checks notes whose cited code changed: keeps, rewrites or flags each lesson |
| `/select` | Picks which notes your course covers |
| `/site` | Builds your course as a local website and serves it on 127.0.0.1; nothing to install |
| `decision` | Records one decision as an ADR; starts when you ask to log a decision |

## How it fits together

The model never writes to `.lc-course/docs/` directly. A skill stages JSON in `.lc-course/staged/`; a CLI validates it with Pydantic, checks every citation against its source (a transcript line in the session's digest, or a file and line range at a commit), then writes every file or none.

| Module | Role |
|---|---|
| `models.py` | `Decision`, `Concept`, `Source`: every field rule and citation check |
| `course.py` | `init`, `session-end` (the hook; fails open), `queue`, `done`, `list`, `check`, `uncheck` |
| `transcript.py` | Digest of a transcript, keyed by raw line number for citations |
| `code.py` | `tree`, `files`, `refs`: the repo at one commit, every line citable; `drift`: what changed since a note cited it |
| `notes.py`, `adr.py`, `validate.py` | Validate staged payloads and write notes and ADRs |
| `concept.py` | Render, read and plan concept notes |
| `cli.py`, `text.py` | Shared helpers |

## Development

```
uv run ruff format learning_curve tests && uv run ruff check && uv run mypy learning_curve tests && uv run pytest -q
```

## Known issues

- The digest relies on undocumented transcript fields (`isMeta`, `isCompactSummary`). A rename leaks those entries back in silently; re-check a fresh transcript after Claude Code upgrades.
- `course done` rewrites the queue in place, so a crash mid-write loses it. Acceptable while transcripts stay on disk.
- Hook failures are logged to `~/.learning-curve/hook.log`, not shown. A `started` line with no `finished` means the hook was killed.
