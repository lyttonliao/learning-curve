# Ignoring files

## The concept

A `.gitignore` file lists files git should leave untracked: `git status` does not offer them and `git add .` skips them. It affects only untracked files; "files already tracked by Git are not affected" ([gitignore § Description](https://git-scm.com/docs/gitignore#_description)). An ignored file therefore never reaches the repo, and nobody who clones it gets a copy.

**Where a rule applies depends on its slashes** ([gitignore § Pattern format](https://git-scm.com/docs/gitignore#_pattern_format)):

- a slash at the start or in the middle *anchors* the pattern: it matches only relative to the folder holding that `.gitignore`;
- no slash, or only a trailing one, lets the pattern match at any depth below that folder;
- a trailing slash matches directories only.

`git check-ignore -v <path>` prints the rule that ignores a path, or nothing if none does ([git-check-ignore § Description](https://git-scm.com/docs/git-check-ignore#_description)). In a scratch repo holding `.course/staged/queue.jsonl`, with each rule in turn as the root `.gitignore`:

```
$ echo 'staged/queue.jsonl' > .gitignore
$ git check-ignore -v .course/staged/queue.jsonl; echo "exit $?"
exit 1
$ echo 'queue.jsonl' > .gitignore
$ git check-ignore -v .course/staged/queue.jsonl
.gitignore:1:queue.jsonl	.course/staged/queue.jsonl
```

`staged/queue.jsonl` has a middle slash, so it means `<root>/staged/queue.jsonl` and misses the file. `queue.jsonl` has none and matches at any depth. Put `staged/` in `.course/.gitignore` instead, and it anchors at `.course/`, next to the files it covers:

```
$ echo 'staged/' > .course/.gitignore
$ git check-ignore -v .course/staged/queue.jsonl
.course/.gitignore:1:staged/	.course/staged/queue.jsonl
```

**A rule that matches too much fails silently.** The file still exists on your machine, so every local run works. Only a fresh clone shows it missing. With `/docs` in the root `.gitignore`, a scratch repo's ADR is ignored, and `git status` lists `docs/` nowhere:

```
$ echo '/docs' > .gitignore
$ git check-ignore -v docs/decisions/0001-x.md
.gitignore:1:/docs	docs/decisions/0001-x.md
$ git status --short
?? .course/
?? .gitignore
```

This repo uses both sides. Per-reader files stay out: `course init` writes `.course/.gitignore` (`6c3f50b:learning_curve/course.py:L31-33`):

```
(course / ".gitignore").write_text(
    "transcripts/\nstaged/\nconfig.json\nselection.json\n", encoding="utf-8"
)
```

Course content must get in: concept notes live in `docs/concepts/`, not in ignored `.course/`.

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

- [gitignore § Description](https://git-scm.com/docs/gitignore#_description), accessed 2026-12-23
- [gitignore § Pattern format](https://git-scm.com/docs/gitignore#_pattern_format), accessed 2026-12-23
- [git-check-ignore § Description](https://git-scm.com/docs/git-check-ignore#_description), accessed 2026-12-23
