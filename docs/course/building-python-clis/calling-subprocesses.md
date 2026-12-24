# Calling subprocesses

## The concept

Every `code` subcommand gets its data by running `git`, and git sometimes fails. Some failures are answers ("no such file at that commit"); others mean the code has a bug. The calling code has to tell them apart.

A child process gives back three things when it ends: its exit status, its stdout and its stderr. It can also fail before it starts, when the program is not found. `subprocess.run` starts the command, waits for it, and returns a `CompletedProcess` holding all three; deciding what they mean is left to the caller ([subprocess § `run`](https://docs.python.org/3.12/library/subprocess.html#subprocess.run)). Ask git for a file the commit does not have:

```
$ python sp_demo.py
check=False -> 128 fatal: path 'nope.py' does not exist in 'HEAD'
check=True  -> CalledProcessError Command '['git', 'cat-file', 'blob', 'HEAD:nope.py']' returned non-zero exit status 128.
```

The same failure came back as a number to inspect with `check=False`, the default, and as an exception with `check=True`. Each rule below handles one of the things a child hands back.

**Exit status: `check=False` when a nonzero exit is an answer, `check=True` when it is a bug.** "No such file at this commit" is something `blob_lines` expects, so it reads `returncode` and returns `None` (`6c3f50b:learning_curve/code.py:L25-30`). `tree` runs on a SHA that `main` already resolved, so git has no expected reason to fail there; if it does, the traceback is the right output (`6c3f50b:learning_curve/code.py:L86-93`). A bad `--rev` is the user's typo, so `main` reads git's stderr and returns it as a JSON error:

```
$ python -m learning_curve.code --rev nosuch tree
      "msg": "fatal: Needed a single revision"
```

**Output: capture it, or it lands in your own.** `capture_output=True` sends the child's stdout and stderr to pipes that Python reads ([subprocess § `run`](https://docs.python.org/3.12/library/subprocess.html#subprocess.run)). Without it, the child writes straight to the parent's streams:

```
$ python -c 'import subprocess; subprocess.run(["git", "cat-file", "blob", "HEAD:nope.py"])'
fatal: path 'nope.py' does not exist in 'HEAD'
```

A model reading the CLI's output would see a `fatal:` line next to a result that is fine.

**Not starting: a missing program raises, whatever `check` says.** With no child, there is no exit status. `run` raises the error from starting it, most often an `OSError` "when trying to execute a non-existent file" ([subprocess § Exceptions](https://docs.python.org/3.12/library/subprocess.html#exceptions)):

```
$ PATH= python -c 'import subprocess; subprocess.run(["git", "status"])'
FileNotFoundError: [Errno 2] No such file or directory: 'git'
```

`repo_error` wraps the call in `try`/`except FileNotFoundError` and returns "git not found" as the reason (`6c3f50b:learning_curve/code.py:L56-63`).

## In this repo

### Map

| Call | `check` | A failure means |
|---|---|---|
| `blob_lines`: `git cat-file blob` | `False` | The ref names a missing file; return `None` (`6c3f50b:learning_curve/code.py:L25-30`) |
| `repo_error`: `git rev-parse --git-dir` | `False` | No git, or not a repo; return the reason (`6c3f50b:learning_curve/code.py:L56-63`) |
| `main`: `git rev-parse` on `--rev` | `False` | The user's typo; print git's stderr as JSON (`6c3f50b:learning_curve/code.py:L262-269`) |
| `tree`: `git ls-tree` | `True` | A bug: the SHA was resolved already (`6c3f50b:learning_curve/code.py:L86-93`) |
| `history`: `git log` | `True` | A bug, same reason (`6c3f50b:learning_curve/code.py:L128-134`) |
| `diff_since`: `git diff` | `True` | A bug: `drift` validated the ref against git first (`6c3f50b:learning_curve/code.py:L40-46`) |

### Traced flow: `code --root /tmp tree` outside a repo

1. `main` parses the arguments and, before any subcommand runs, calls `repo_error` (`6c3f50b:learning_curve/code.py:L253`).
2. `repo_error` runs `git -C /tmp rev-parse --git-dir` with `check=False`; git exits 128 (`6c3f50b:learning_curve/code.py:L59-61`).
3. The exit code is not 0, so `repo_error` returns `/tmp is not a git repository` (`6c3f50b:learning_curve/code.py:L63`).
4. `main` prints that reason as a JSON error and returns 1, so `tree` never runs its `check=True` call:

```
$ python -m learning_curve.code --root /tmp tree
      "msg": "/tmp is not a git repository"
```

The checks with `check=False` sit in front of the calls with `check=True`. A `check=True` call can then raise only on a failure nobody expected.

## Footnotes

- `test_refs_reports_missing_git` sets `PATH` to empty with `monkeypatch.setenv`, so the `FileNotFoundError` branch runs without uninstalling git (`6c3f50b:tests/test_code.py:L147-151`).
- `-C <root>` runs git as if started in `root`, so the CLI's own working directory never matters.

## Sources

- [subprocess § `run`](https://docs.python.org/3.12/library/subprocess.html#subprocess.run), accessed 2026-12-24
- [subprocess § Exceptions](https://docs.python.org/3.12/library/subprocess.html#exceptions), accessed 2026-12-24
