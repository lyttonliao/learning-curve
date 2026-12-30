# Ignoring files

## The concept

Every project has files that must stay out of the repo, such as build output, local config or secrets, and files that must get in. An ignore rule that matches the wrong set works on the machine that wrote it, because the file is still on that disk, and fails only on a fresh clone or in someone else's commit.

### What an ignore rule is

A `.gitignore` file lists patterns for "intentionally untracked files that Git should ignore" ([gitignore § Description](https://git-scm.com/docs/gitignore#_description)). Deciding whether git ignores a path has four stages:

1. **Track.** A path is *tracked* once it is in the index, git's list of files for the next commit. Ignore rules apply only to untracked paths; "files already tracked by Git are not affected".
2. **Collect.** Git gathers rules from several sources, highest precedence first: patterns given on the command line; `.gitignore` files in the path's folder and each parent up to the repo root, a deeper file overriding a higher one; `.git/info/exclude`; and the file named by `core.excludesFile` (same section). Within one source, the last matching pattern decides.
3. **Match.** Each pattern is matched relative to the folder its `.gitignore` sits in ([gitignore § Pattern format](https://git-scm.com/docs/gitignore#_pattern_format)). A slash at the start or in the middle *anchors* the pattern to that folder; with no slash, or only a trailing one, it matches at any depth below. A trailing slash matches folders only. `*` matches anything except a slash, and a leading `!` re-includes what an earlier pattern excluded.
4. **Skip.** An ignored path is left out of `git status` and out of `git add .`. `git check-ignore -v <path>` prints the source, line and pattern that ignores it, and exits 1 when none does ([git-check-ignore § -v](https://git-scm.com/docs/git-check-ignore#Documentation/git-check-ignore.txt--v)).

In a scratch repo holding `main.py`, `notes.txt`, `app.log`, `logs/debug.log`, `logs/keep.log`, `data/cache/index.json` and `docs/guide.md`, one unanchored rule hides every log:

```
$ echo '*.log' > .gitignore
$ git status --short --untracked-files=all
?? .gitignore
?? data/cache/index.json
?? docs/guide.md
?? main.py
?? notes.txt
$ git check-ignore -v logs/debug.log
.gitignore:1:*.log	logs/debug.log
```

The same rule written to be more specific misses. `cache/index.json` has a middle slash, so it is anchored at the root and means `<root>/cache/index.json`; the bare name has no slash and matches at any depth:

```
$ echo 'cache/index.json' > .gitignore
$ git check-ignore -v data/cache/index.json; echo "exit $?"
exit 1
$ echo 'index.json' > .gitignore
$ git check-ignore -v data/cache/index.json
.gitignore:1:index.json	data/cache/index.json
```

**What `.dockerignore` does differently.** Its patterns look the same but match from the root of the build context: `*.md` excludes Markdown files "right under the context directory", and files in subfolders "are still included" ([Build context § Syntax](https://docs.docker.com/build/concepts/context/#syntax)). In a `.gitignore`, `*.md` matches at every depth. A rule copied between the two files changes what it covers.

### Rules

**Put a rule in the `.gitignore` next to its files.** A rule there anchors at its own folder, covers only that folder's tree, and moves with it:

```
$ echo 'cache/' > data/.gitignore
$ git check-ignore -v data/cache/index.json
data/.gitignore:1:cache/	data/cache/index.json
```

**A file inside an ignored folder cannot be re-included.** Git does not look inside an excluded folder, so a `!` rule for a file in it has no effect ([gitignore § Pattern format](https://git-scm.com/docs/gitignore#_pattern_format)). Ignore the folder's contents instead of the folder:

```
$ printf 'logs/\n!logs/keep.log\n' > .gitignore
$ git check-ignore -v logs/keep.log
.gitignore:1:logs/	logs/keep.log
$ printf 'logs/*\n!logs/keep.log\n' > .gitignore
$ git check-ignore -v logs/keep.log
.gitignore:2:!logs/keep.log	logs/keep.log
```

The second run names the `!` rule as the last match, so `keep.log` is not ignored.

**Shared rules go in `.gitignore`, personal ones in `.git/info/exclude`.** A committed `.gitignore` applies to every clone; `.git/info/exclude` is never committed and suits files "specific to one user's workflow", and `core.excludesFile` suits files to ignore in every repo, such as an editor's backups ([gitignore § Description](https://git-scm.com/docs/gitignore#_description)):

```
$ echo notes.txt > .git/info/exclude
$ git check-ignore -v notes.txt
.git/info/exclude:1:notes.txt	notes.txt
```

**A rule that matches too much fails silently, so check what must ship.** Meant for a generated `doc-build/`, the rule `/doc*` also hides `docs/`, and `git status` does not list it at all:

```
$ echo '/doc*' > .gitignore
$ git status --short
?? .gitignore
?? app.log
?? data/
?? logs/
?? main.py
$ git check-ignore -v docs/guide.md
.gitignore:1:/doc*	docs/guide.md
```

Run `git check-ignore -v` on a file that must be committed before trusting a new rule.

**A rule never untracks a file.** With `docs/guide.md` committed, then `docs/` set as the `.gitignore`, the rule matches (`--no-index` skips the tracked check), yet the file stays tracked and its edits still show:

```
$ git check-ignore -v docs/guide.md; echo "exit $?"
exit 1
$ git check-ignore -v --no-index docs/guide.md
.gitignore:1:docs/	docs/guide.md
$ echo y >> docs/guide.md; git status --short -- docs
 M docs/guide.md
```

To stop tracking it, remove it from the index with `git rm --cached`; the rule then keeps it out ([gitignore § Notes](https://git-scm.com/docs/gitignore#_notes)).

## In this repo

`course init` opts a repo in to capture, and keeps one reader's files out of it while the course itself gets committed. Its convention: every per-reader path lives under `.course/`, ignored by a `.gitignore` that `init` writes inside `.course/` (`6c3f50b:learning_curve/course.py:L31-33`), and everything shared lives outside it.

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
3. **Collect and match.** It writes `.course/.gitignore` with the four rules (`6c3f50b:learning_curve/course.py:L31-33`). Each anchors at `.course/`, because that is where the file sits: `staged/` matches `.course/staged/`, not a `staged/` elsewhere in the user's repo.
4. **Skip.** With a level, it writes `config.json` (`6c3f50b:learning_curve/course.py:L34-36`), which the rule from step 3 already ignores, so it never shows in `git status`.

The write uses `write_text`, which replaces the file, so a rerun restores the rules rather than appending duplicates; a test runs `init` twice and asserts the exact four lines (`6c3f50b:tests/test_course.py:L28-35`).

The split between ignored and committed is [ADR 0033](../../decisions/0033-commit-concept-notes-in-docs-concepts.md). The problem: concept notes need a home, and transcripts stay ignored because they may hold secrets. The options: `docs/concepts/`, committed next to the ADRs, or `.course/`, ignored with the transcripts as derived data. The choice: `docs/concepts/`, so "the course survives a clone" (`6c3f50b:docs/decisions/0033-commit-concept-notes-in-docs-concepts.md:L17`).

The repo has hit the silent failure twice. Its first `.gitignore` held `/docs`, which would have kept every ADR out; commit `c1d27d8` removed it. Later, the golden set of reference grades "lived only in gitignored .course/staged/", and commit `6a56d91` moved it to `evals/`.

Notes: [A slash inside a `.gitignore` pattern anchors it](../../concepts/a-slash-inside-a-gitignore-pattern-anchors-it.md), [An ignored directory never reaches the repo](../../concepts/an-ignored-directory-never-reaches-the-repo.md), [A project opts in by running init; `.course/` ignores its transcripts](../../concepts/a-project-opts-in-by-running-init-course-ignores-its-transcr.md)

## Footnotes

- `init` overwrites `.course/.gitignore`, so a rule a user adds there by hand is lost on the next `course init`.
- This repo's root `.gitignore` ignores the personal `study/` folder (`6c3f50b:.gitignore:L5-6`); per the shared-versus-personal rule it could live in `.git/info/exclude` instead.

## Sources

- [gitignore § Description](https://git-scm.com/docs/gitignore#_description), accessed 2026-12-24
- [gitignore § Pattern format](https://git-scm.com/docs/gitignore#_pattern_format), accessed 2026-12-24
- [gitignore § Notes](https://git-scm.com/docs/gitignore#_notes), accessed 2026-12-27
- [git-check-ignore § -v](https://git-scm.com/docs/git-check-ignore#Documentation/git-check-ignore.txt--v), accessed 2026-12-27
- [Build context § Syntax](https://docs.docker.com/build/concepts/context/#syntax), accessed 2026-12-27
