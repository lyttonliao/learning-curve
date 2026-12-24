# Ignoring files

## The concept

Some files must stay out of the repo, such as one reader's course state; others must get in, such as the notes. A rule that matches the wrong set works on your machine and fails only on a fresh clone.

Before git tracks a new path, it checks the path against the rules in `.gitignore` files; a match leaves it untracked, so `git status` does not list it and `git add .` skips it. Each rule is a pattern read relative to the folder its `.gitignore` sits in, and its slashes decide where it matches ([gitignore § Pattern format](https://git-scm.com/docs/gitignore#_pattern_format)): a slash at the start or in the middle *anchors* it to that folder; no slash, or only a trailing one, matches at any depth; a trailing slash matches folders only. `git check-ignore -v <path>` prints the rule that ignores a path, and exits 1 if none does ([git-check-ignore § Description](https://git-scm.com/docs/git-check-ignore#_description)). In a scratch repo holding `.course/staged/queue.jsonl`, with each rule in turn as the root `.gitignore`:

```
$ echo 'staged/queue.jsonl' > .gitignore
$ git check-ignore -v .course/staged/queue.jsonl; echo "exit $?"
exit 1
$ echo 'queue.jsonl' > .gitignore
$ git check-ignore -v .course/staged/queue.jsonl
.gitignore:1:queue.jsonl	.course/staged/queue.jsonl
```

The longer, more specific rule missed. Its middle slash anchored it to the root, so it meant `<root>/staged/queue.jsonl`. The bare name had no slash and matched at any depth.

**Anchoring: put a rule in the `.gitignore` next to its files.** `staged/` in `.course/.gitignore` anchors at `.course/`, covers only that folder, and moves with it:

```
$ echo 'staged/' > .course/.gitignore
$ git check-ignore -v .course/staged/queue.jsonl
.course/.gitignore:1:staged/	.course/staged/queue.jsonl
```

**Matching: a rule that matches too much fails silently.** The ignored file still exists locally, so every local run works. With `/docs` in the root `.gitignore`, a scratch repo's ADR is ignored, and `git status` does not list `docs/` at all:

```
$ echo '/docs' > .gitignore
$ git check-ignore -v docs/decisions/0001-x.md
.gitignore:1:/docs	docs/decisions/0001-x.md
$ git status --short
?? .course/
?? .gitignore
```

Run `git check-ignore -v` on a file that must ship before trusting a new rule.

**Tracking: a rule never untracks a file.** The check runs only for untracked paths; "files already tracked by Git are not affected" ([gitignore § Description](https://git-scm.com/docs/gitignore#_description)). With the ADR committed, then `docs/` added to `.gitignore`:

```
$ git check-ignore -v docs/decisions/0001-x.md; echo "exit $?"
exit 1
$ git check-ignore -v --no-index docs/decisions/0001-x.md
.gitignore:1:docs/	docs/decisions/0001-x.md
$ echo y >> docs/decisions/0001-x.md; git status --short
 M docs/decisions/0001-x.md
```

The rule matches (`--no-index` skips the tracked check), yet the file stays tracked and its edits still show. To stop tracking it, `git rm --cached` it ([git-rm § --cached](https://git-scm.com/docs/git-rm#Documentation/git-rm.txt---cached)).

This repo keeps per-reader files out with a `.gitignore` that `course init` writes inside `.course/` (`6c3f50b:learning_curve/course.py:L31-33`), and keeps notes in `docs/concepts/`, outside it.

## In this repo

### Map

| Path | Tracked? | Why |
|---|---|---|
| `.course/transcripts/` | ignored | copies of session transcripts, which may hold secrets (`6c3f50b:learning_curve/course.py:L23-24`) |
| `.course/staged/` | ignored | payloads quote transcript text, so the same risk (commit `cba64c1`) |
| `.course/config.json`, `.course/selection.json` | ignored | one reader's level and picks (`6c3f50b:learning_curve/course.py:L23-24`) |
| `.course/.gitignore` | tracked | the rule itself, committed so it applies in this repo too (commit `4fd97cb`) |
| `docs/concepts/`, `docs/decisions/`, `evals/` | tracked | the course, the ADRs and the reference grades, which must survive a clone |

### Traced flow: `course init --level senior`

1. `main` sends `init` to `init(args.root, args.level)` (`6c3f50b:learning_curve/course.py:L256-257`).
2. `init` creates `.course/transcripts/` and `.course/staged/` (`6c3f50b:learning_curve/course.py:L28-30`).
3. It writes `.course/.gitignore` with the four rules (`6c3f50b:learning_curve/course.py:L31-33`). Each anchors at `.course/`, because that is where the file sits: `staged/` matches `.course/staged/`, not a `staged/` elsewhere in the user's repo.
4. With a level, it writes `config.json` (`6c3f50b:learning_curve/course.py:L34-36`), which the rule from step 3 already ignores.

The write uses `write_text`, which replaces the file, so a rerun restores the rules rather than appending duplicates; a test runs `init` twice and asserts the exact four lines (`6c3f50b:tests/test_course.py:L28-35`).

The split between ignored and committed is [ADR 0033](../../decisions/0033-commit-concept-notes-in-docs-concepts.md). The problem: concept notes need a home, and transcripts stay ignored because they may hold secrets. The options: `docs/concepts/`, committed next to the ADRs, or `.course/`, ignored with the transcripts as derived data. The choice: `docs/concepts/`, so "the course survives a clone" (`6c3f50b:docs/decisions/0033-commit-concept-notes-in-docs-concepts.md:L17`).

The repo has hit the silent failure twice. Its first `.gitignore` held `/docs`, which would have kept every ADR out; commit `c1d27d8` removed it. Later, the golden set of reference grades "lived only in gitignored .course/staged/", and commit `6a56d91` moved it to `evals/`.

## Footnotes

- `init` overwrites `.course/.gitignore`, so a rule a user adds there by hand is lost on the next `course init`.
- Rules for one person's files only, such as this repo's `study/` (`6c3f50b:.gitignore:L5-6`), can also go in `.git/info/exclude`, which is never committed ([gitignore § Description](https://git-scm.com/docs/gitignore#_description)).

## Sources

- [gitignore § Description](https://git-scm.com/docs/gitignore#_description), accessed 2026-12-24
- [gitignore § Pattern format](https://git-scm.com/docs/gitignore#_pattern_format), accessed 2026-12-24
- [git-check-ignore § Description](https://git-scm.com/docs/git-check-ignore#_description), accessed 2026-12-24
- [git-rm § --cached](https://git-scm.com/docs/git-rm#Documentation/git-rm.txt---cached), accessed 2026-12-24
