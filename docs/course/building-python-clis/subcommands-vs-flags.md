# Parsing argv: arguments, flags and subcommands

## The concept

argv is a list of strings. Before a program can do anything, it has to decide which job the words ask for, turn each value into the type the job needs, and refuse a line that means nothing, with a message that says why.

### What an argument parser is

An *argument parser* is a declaration of the command lines a program accepts, plus the code that checks argv against it. The words it reads come in three kinds ([Command Line Interface Guidelines § Arguments and flags](https://clig.dev/#arguments-and-flags)):

- a positional *argument* means something by its place: `cp foo bar`;
- a *flag* (or option) means something by its name, in any order: `--width 400`, `--dry-run`;
- a *subcommand* is a first word that picks which job, and which parser, reads the rest: `git commit`, `docker container create`.

Python's standard parser is `argparse`. Using it has four stages:

1. **Declare.** `parser.add_argument("image")` declares a positional; a name starting with `-` declares a flag ([argparse § name or flags](https://docs.python.org/3.12/library/argparse.html#name-or-flags)). Keyword arguments say how to read it: `type=int` converts the string, `action="store_true"` makes a flag that takes no value, `nargs="?"` makes a positional optional, `choices=[...]` limits the values.
2. **Parse.** `parser.parse_args(argv)` matches the words against the declaration and returns a `Namespace`, an object with one attribute per argument, converted ([argparse § The parse_args() method](https://docs.python.org/3.12/library/argparse.html#the-parse-args-method)).
3. **Reject.** A word that fits nothing, a missing positional or a value that fails its `type` stops the parse: argparse prints the usage line and the error to stderr and exits with status 2 ([argparse § exit_on_error](https://docs.python.org/3.12/library/argparse.html#exit-on-error)).
4. **Dispatch.** The program reads the `Namespace` and runs the job it names.

A parser for `resize`:

```
parser = argparse.ArgumentParser(prog="resize")
parser.add_argument("image")
parser.add_argument("--width", type=int, default=800)
parser.add_argument("--dry-run", action="store_true")
args = parser.parse_args(argv)
```

Given `cat.png --width 400`, and given a width that is not a number:

```
$ python resize.py cat.png --width 400
Namespace(image='cat.png', width=400, dry_run=False)
$ python resize.py cat.png --width wide; echo "exit $?"
usage: resize [-h] [--width WIDTH] [--dry-run] image
resize: error: argument --width: invalid int value: 'wide'
exit 2
```

`width` arrived as the integer `400`, the unset flag as `False`; the bad line never reached the program's logic.

**What reading `sys.argv` by hand does not do.** `image, width = sys.argv[1], sys.argv[2]` has no names, no types and no usage message. Given `--width 400`, it takes `--width` as the image and `"400"` as a string width, and given no words it crashes with an `IndexError`. A parser does those checks once, the same way for every command.

### Rules

**A flag changes how the job runs; a subcommand changes which job.** `--verbose` keeps the job and changes its manner. `commit` and `push` are different jobs with different inputs, so each gets its own parser ([Command Line Interface Guidelines § Subcommands](https://clig.dev/#subcommands)). A flag that switches the job lets callers type combinations that mean nothing, such as the switch plus arguments only the other job reads.

**Each subcommand parses only its own words.** `add_subparsers()` returns an object whose `add_parser(name)` gives each job its own parser, "a particularly good idea when a program performs several different functions which require different kinds of command-line arguments" ([argparse § Sub-commands](https://docs.python.org/3.12/library/argparse.html#sub-commands)). A word one job does not take is an error, not an ignored extra. With `img resize IMAGE` and `img list`:

```
$ python img.py list cat.png; echo "exit $?"
usage: img [-h] [--verbose] {resize,list} ...
img: error: unrecognized arguments: cat.png
exit 2
```

**Options of the top parser go before the subcommand.** The top parser reads words until it meets the subcommand, then hands the rest to that subcommand's parser. A `--verbose` declared on `img` is shared by every job, but only in front of the job's name:

```
$ python img.py resize cat.png --verbose
usage: img [-h] [--verbose] {resize,list} ...
img: error: unrecognized arguments: --verbose
$ python img.py --verbose resize cat.png
Namespace(verbose=True, command='resize', image='cat.png', width=800)
```

**Require a subcommand, or a bare command does nothing.** `add_subparsers(dest="command")` stores the job's name in `args.command`, but by default a subcommand is optional:

```
$ python img.py; echo "exit $?"
Namespace(verbose=False, command=None)
exit 0
```

No job ran and the status says success. `add_subparsers(dest="command", required=True)` makes the bare command a usage error with status 2.

## In this repo

Every command parses with `argparse`. Two have several jobs and use subcommands; three do one job and take flags; the convention is `--root` on the top parser of every command, defaulting to the working directory.

### Map

| Command | Shape | Code |
|---|---|---|
| `course` | 7 subcommands: `init`, `session-end`, `queue`, `done`, `list`, `check`, `uncheck` | `6c3f50b:learning_curve/course.py:L223-233` |
| `code` | 5 subcommands: `tree`, `files`, `refs`, `drift`, `history` | `6c3f50b:learning_curve/code.py:L237-252` |
| `validate` | One job, plus a `--schema` flag that prints the schema instead | `6c3f50b:learning_curve/validate.py:L38-43` |
| `notes` | One job, plus a `--check` flag that skips the write | `6c3f50b:learning_curve/notes.py:L25-30` |
| `adr`, `transcript` | One job | `6c3f50b:learning_curve/adr.py:L99-103`, `6c3f50b:learning_curve/transcript.py:L75-77` |

### Traced flow: `course done s1 s2`

1. **Declare.** `course` puts `--root` on the top parser and declares a subparser per job, each with only the arguments that job takes (`6c3f50b:learning_curve/course.py:L223-229`):

   ```
   parser.add_argument("--root", type=Path, default=Path.cwd(), help="project root")
   sub = parser.add_subparsers(dest="command", required=True)
   sub.add_parser("init").add_argument("--level", choices=LEVELS)
   sub.add_parser("session-end", help="SessionEnd hook; reads hook JSON on stdin")
   sub.add_parser("queue")
   sub.add_parser("done").add_argument("ids", nargs="+")
   ```

   `done` needs at least one id; `queue` takes none; `--level` accepts only the four level names.

2. **Parse.** `parse_args` returns `command='done'`, `ids=['s1', 's2']` and `root` as a `Path` (`6c3f50b:learning_curve/course.py:L233`).

3. **Reject.** Had the line been `course queue s1`, the `queue` parser would have refused `s1`:

   ```
   $ python -m learning_curve.course queue s1
   python3 -m learning_curve.course: error: unrecognized arguments: s1
   ```

   Likewise `code tree --rev HEAD` fails, because `--rev` belongs to the top `code` parser and must come before `tree`.

4. **Dispatch.** `main` handles `session-end` itself and hands every other job to `run` (`6c3f50b:learning_curve/course.py:L235-246`), which branches on `args.command` and calls `done(args.root, args.ids)` (`6c3f50b:learning_curve/course.py:L254-269`).

Two commands chose a flag where a subcommand was possible. `notes --check` runs the same job minus the write, so it is a "how", and a flag fits. `validate --schema` is a different job. Decision: **schema is a flag on `validate`, not a subcommand** ([ADR 0007](../../decisions/0007-schema-is-a-flag-on-validate-not-a-subcommand.md)): a three-line branch in the same entry point, at the cost the ADR names, that `validate --schema payload.json` silently ignores the file. Subcommands would have made that combination impossible to type; the ADR's upgrade trigger is `validate` growing another job.

Decision: **keep argparse** ([ADR 0099](../../decisions/0099-keep-argparse-for-clis-with-subcommands.md)), over `typer`: more verbose, but no dependency, and every command gets the same usage error and exit 2. [ADR 0006](../../decisions/0006-argparse-for-the-first-cli.md) had chosen it provisionally, to revisit once a CLI needed subcommands. The same ADR moved `transcript` to argparse: it had indexed argv by hand and crashed with an `IndexError` when run with no file.

Notes: [A flag configures a job; a subcommand selects one](../../concepts/a-flag-configures-a-job-a-subcommand-selects-one.md), [argparse: optional positional and `store_true` flag](../../concepts/argparse-optional-positional-and-store-true-flag.md), [A dry run is the real path with the write cut off](../../concepts/a-dry-run-is-the-real-path-with-the-write-cut-off.md)

## Footnotes

- `validate --schema` returns before any stdin read, because with no file named and nothing piped in, reading stdin would wait for input (`6c3f50b:learning_curve/validate.py:L45-47`).

## Sources

- [Command Line Interface Guidelines § Arguments and flags](https://clig.dev/#arguments-and-flags), accessed 2026-12-27
- [Command Line Interface Guidelines § Subcommands](https://clig.dev/#subcommands), accessed 2026-12-27
- [argparse § name or flags](https://docs.python.org/3.12/library/argparse.html#name-or-flags), accessed 2026-12-27
- [argparse § The parse_args() method](https://docs.python.org/3.12/library/argparse.html#the-parse-args-method), accessed 2026-12-27
- [argparse § exit_on_error](https://docs.python.org/3.12/library/argparse.html#exit-on-error), accessed 2026-12-27
- [argparse § Sub-commands](https://docs.python.org/3.12/library/argparse.html#sub-commands), accessed 2026-12-27
