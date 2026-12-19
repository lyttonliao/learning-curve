# Subcommands vs flags

## The concept

Three ways to pass input to a command ([Command Line Interface Guidelines § Arguments and flags](https://clig.dev/#arguments-and-flags)):

- **Arguments**: positional, order matters (`cp foo bar`).
- **Flags**: named, order does not matter (`--recursive`, `--file foo.txt`). The guidelines say to prefer flags to args: clearer, and easier to extend without breaking callers.
- **Subcommands**: a verb that selects a whole mode, each with its own arguments (`git commit`, `docker container create`). They suit a tool that does several related things and share flags, help and configuration across them ([§ Subcommands](https://clig.dev/#subcommands)).

The test between a flag and a subcommand: does the option change *how* the command does its one job, or *which* job it does? `--verbose` changes how. `commit` vs `push` changes which, and each job takes different inputs. A flag that changes the job lets callers type combinations that mean nothing.

In Python, `argparse.ArgumentParser.add_subparsers()` returns an object whose `add_parser(name)` gives each subcommand its own parser ([argparse § Sub-commands](https://docs.python.org/3.12/library/argparse.html#sub-commands)). The docs: splitting is "a particularly good idea when a program performs several different functions which require different kinds of command-line arguments".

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

Decision: **argparse** ([ADR 0006](../../decisions/0006-argparse-for-the-first-cli.md)), over `typer` and `click`: no dependency at the size of the first CLI. It is provisional, with the upgrade trigger "A CLI needs subcommands (`course.py`: init, queue, done, session-end)." `course` and `code` now have subcommands and still use `argparse`; the ADR has not been revisited.

## Footnotes

- `required=True` on `add_subparsers` makes a bare `course` a usage error instead of a run with `command=None`.

## Sources

- [Command Line Interface Guidelines § Arguments and flags](https://clig.dev/#arguments-and-flags), accessed 2026-12-18
- [Command Line Interface Guidelines § Subcommands](https://clig.dev/#subcommands), accessed 2026-12-18
- [argparse § Sub-commands](https://docs.python.org/3.12/library/argparse.html#sub-commands), accessed 2026-12-18
