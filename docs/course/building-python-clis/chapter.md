# Building Python CLIs

A command-line program is called by people, scripts and other programs that cannot see inside it. Everything they learn about a run comes through a narrow, fixed interface, so a program that gets the interface wrong is broken for its callers even when its logic is right.

## The model

A CLI program is a process with one way in and three ways out. The shell turns a typed line into a list of words, *argv* (the argument vector), and starts the program with it. The program's entry point hands argv to a parser, which decides which job to do and with which values, or rejects the line. The program then writes its result to stdout and its messages to stderr, and it ends with an exit status: 0 for success, anything else for failure. When it fails, the message is the only help its caller gets. The program can also start programs of its own, and it reads their argv-in, streams-and-status-out the same way its own caller reads it. The Command Line Interface Guidelines give the basic rules for each part ([Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics)).

| Part of the model | Question | Section |
|---|---|---|
| The line becomes argv | What does the shell do before the program starts? | How the shell runs a command line |
| The entry point | How does a module become a command and stay importable? | `python -m` entry points |
| Parsing argv | Which words pick the job, and which configure it? | Parsing argv: arguments, flags and subcommands |
| Out: the status | How does the caller know it worked? | Exit codes |
| Out: the streams | Where does data go, and where do messages go? | stdout for data, stderr for errors |
| Out: the message | Can the caller fix the problem from the message alone? | Actionable errors |
| Child programs | How does a program run another and read its answer? | Calling subprocesses |

Everything a skill or hook does to the disk goes through one of six commands: `validate`, `adr`, `notes`, `course`, `code` and `transcript`. Each is a module run with `python -m`, and each parses with `argparse`. Their main caller is a language model, which reads their output, branches on their exit status and retries on their errors. It cannot ask what an ambiguous output meant, so the conventions in this chapter carry more weight here than usual.

## Sections

1. [How the shell runs a command line](shell-pitfalls.md) (used): the line becomes argv.
2. [`python -m` entry points](python-m-entry-points.md) (used): the entry point.
3. [Parsing argv: arguments, flags and subcommands](subcommands-vs-flags.md) (used): parsing argv.
4. [Exit codes](exit-codes.md) (used): out, the status.
5. [stdout for data, stderr for errors](stdout-and-stderr.md) (used): out, the streams.
6. [Actionable errors](actionable-errors.md) (used): out, the message.
7. [Calling subprocesses](calling-subprocesses.md) (used): child programs.

The repo requires Python 3.12 or later (`6c3f50b:pyproject.toml:L4`); the cited Python docs are 3.12's.

## Sources

- [Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics), accessed 2026-12-27
