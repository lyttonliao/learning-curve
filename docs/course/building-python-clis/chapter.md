# Building Python CLIs

Everything a skill or hook does to the disk goes through a command: `validate`, `adr`, `notes`, `course`, `code`, `transcript`. The model is the main user of these commands. It reads their output, branches on their exit code, and retries on their errors. A CLI here is the API between judgment and code, so the usual CLI conventions carry more weight than usual: a model cannot guess what an ambiguous output meant.

## What the topic is made of

The Command Line Interface Guidelines give the basic rules ([Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics)): use an argument-parsing library, return zero on success and non-zero on failure, send primary and machine-readable output to stdout, and send messaging to stderr. Python adds how a module becomes a command.

| Concern | Question | Section |
|---|---|---|
| Shape | One command with flags, or subcommands? | Subcommands vs flags |
| Outcome | How does the caller know it worked? | Exit codes |
| Output | Where does data go, where do errors go? | stdout for data, stderr for errors |
| Entry | How does `python -m` find and run the code? | `python -m` entry points |

Five of the six commands use `argparse` from the standard library; `transcript` reads `argv[0]` directly (`de2a08d:learning_curve/transcript.py:L69-71`).

## Sections

1. [Subcommands vs flags](subcommands-vs-flags.md) (used)
2. [Exit codes](exit-codes.md) (used)
3. [stdout for data, stderr for errors](stdout-and-stderr.md) (used)
4. [`python -m` entry points](python-m-entry-points.md) (used)

## Sources

- [Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics), accessed 2026-12-18
