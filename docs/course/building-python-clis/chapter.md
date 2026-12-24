# Building Python CLIs

Everything a skill or hook does to the disk goes through a command: `validate`, `adr`, `notes`, `course`, `code`, `transcript`. The model is the main caller of these commands: it reads their output, branches on their exit code, and retries on their errors. A model cannot guess what an ambiguous output meant, so the usual CLI conventions carry more weight here than usual.

## The model

A CLI is a program the shell starts with a list of words. The shell first rewrites the typed line into those words. The program parses them to learn which job to do and how. It writes its result to stdout and its messages to stderr. It ends with an exit status that says whether it worked. In Python, `python -m` turns a module into such a program. Along the way the program may start programs of its own, such as `git`, and read their answers the same way. The Command Line Interface Guidelines give the basic rules for each part ([Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics)).

| Part of the model | Question | Section |
|---|---|---|
| The shell | What does the shell do to a line before the program runs? | How the shell runs a command line |
| Parsing | One command with flags, or subcommands? | Subcommands vs flags |
| Ending | How does the caller know it worked? | Exit codes |
| Output | Where does data go, where do messages go? | stdout for data, stderr for errors |
| Messages | Can the caller fix it from the message alone? | Actionable errors |
| Starting | How does a module become a command? | `python -m` entry points |
| Child programs | Is a nonzero exit from git an answer or a bug? | Calling subprocesses |

Five of the six commands parse with `argparse` from the standard library; `transcript` reads `argv[0]` directly (`de2a08d:learning_curve/transcript.py:L69-71`).

## Sections

1. [How the shell runs a command line](shell-pitfalls.md) (used)
2. [Subcommands vs flags](subcommands-vs-flags.md) (used)
3. [Exit codes](exit-codes.md) (used)
4. [stdout for data, stderr for errors](stdout-and-stderr.md) (used)
5. [Actionable errors](actionable-errors.md) (used)
6. [`python -m` entry points](python-m-entry-points.md) (used)
7. [Calling subprocesses](calling-subprocesses.md) (used)

## Sources

- [Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics), accessed 2026-12-18
