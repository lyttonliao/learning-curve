# Subcommands vs flags

## The concept

A command that does one job grows a second one, and the caller needs a way to say which job, and how. The choice decides which combinations of input a caller can type, including ones that mean nothing.

The shell hands the program a list of words, `argv`; a parser in the program decides what each word means. A positional *argument* means something by its place (`cp foo bar`). A *flag* means something by its name, in any order (`--recursive`). A *subcommand* is a first word that picks which parser reads the rest (`git commit`, `docker container create`) ([Command Line Interface Guidelines § Arguments and flags](https://clig.dev/#arguments-and-flags)). Because each subcommand has its own parser, a word one job does not take is an error, not a silently ignored extra:

```
$ python -m learning_curve.course queue s1
python3 -m learning_curve.course: error: unrecognized arguments: s1
$ echo $?
2
```

`queue` takes no ids, so its parser rejects `s1`; `done s1` would accept it. The rules below follow from who parses which word.

**A flag changes how the job runs; a subcommand changes which job.** `--verbose` keeps the job and changes its manner. `commit` and `push` are different jobs with different inputs, so each gets its own parser and its own arguments ([Command Line Interface Guidelines § Subcommands](https://clig.dev/#subcommands)). A flag that switches the job lets callers type combinations that mean nothing.

**An option on the top parser is shared, and it goes before the subcommand.** The top parser reads words until the subcommand, then hands the rest over. `--rev` belongs to `code` itself, so after `tree` nobody reads it:

```
$ python -m learning_curve.code tree --rev HEAD
python3 -m learning_curve.code: error: unrecognized arguments: --rev HEAD
```

`code --rev HEAD tree` works, and so does `--rev` for every other subcommand.

**In Python, `add_subparsers` builds one parser per job.** `argparse.ArgumentParser.add_subparsers()` returns an object whose `add_parser(name)` gives each subcommand its own parser, "a particularly good idea when a program performs several different functions which require different kinds of command-line arguments" ([argparse § Sub-commands](https://docs.python.org/3.12/library/argparse.html#sub-commands)). This repo's `course` declares seven, each with only the arguments its job takes (`de2a08d:learning_curve/course.py:L210-217`).

## In this repo

### Map

| Command | Shape | Code |
|---|---|---|
| `course` | 7 subcommands: `init`, `session-end`, `queue`, `done`, `list`, `check`, `uncheck` | `de2a08d:learning_curve/course.py:L208-218` |
| `code` | 3 subcommands: `tree`, `files`, `refs` | `de2a08d:learning_curve/code.py:L98-107` |
| `validate` | One job, with a `--schema` flag that prints instead | `de2a08d:learning_curve/validate.py:L37-42` |
| `notes` | One job, with a `--check` flag that skips the write | `de2a08d:learning_curve/notes.py:L24-29` |
| `adr` | One job | `de2a08d:learning_curve/adr.py:L98-102` |

### Traced flow: `course done s1 s2`

1. `course` declares a subparser per job, each with only the arguments that job takes (`de2a08d:learning_curve/course.py:L210-217`):

   ```
   sub = parser.add_subparsers(dest="command", required=True)
   sub.add_parser("init").add_argument("--level", choices=LEVELS)
   sub.add_parser("session-end", help="SessionEnd hook; reads hook JSON on stdin")
   sub.add_parser("queue")
   sub.add_parser("done").add_argument("ids", nargs="+")
   ```

   `done` requires at least one id; `queue` takes none. `course queue s1` is a usage error, not an ignored argument.

2. `--root` is declared on the top-level parser (`de2a08d:learning_curve/course.py:L209`), so every subcommand shares it: the "sharing" the guidelines name.

3. `main` dispatches on `args.command` (`de2a08d:learning_curve/course.py:L220-243`).

Two commands chose a flag where a subcommand was possible. `notes --check` runs the same job minus the write, so it is a "how", and a flag fits. `validate --schema` does a different job. Decision: **schema is a flag** ([ADR 0007](../../decisions/0007-schema-is-a-flag-on-validate-not-a-subcommand.md)). Subcommands would make `validate --schema file.json` impossible to type; the flag is a three-line branch.

Decision: **argparse** ([ADR 0099](../../decisions/0099-keep-argparse-for-clis-with-subcommands.md)), over `typer`: more verbose, but no dependency. [ADR 0006](../../decisions/0006-argparse-for-the-first-cli.md) had chosen it provisionally, to revisit once a CLI needed subcommands. `course` and `code` now have them, and `add_subparsers` covers both.

## Footnotes

- `required=True` on `add_subparsers` makes a bare `course` a usage error instead of a run with `command=None`.

## Sources

- [Command Line Interface Guidelines § Arguments and flags](https://clig.dev/#arguments-and-flags), accessed 2026-12-18
- [Command Line Interface Guidelines § Subcommands](https://clig.dev/#subcommands), accessed 2026-12-18
- [argparse § Sub-commands](https://docs.python.org/3.12/library/argparse.html#sub-commands), accessed 2026-12-18
