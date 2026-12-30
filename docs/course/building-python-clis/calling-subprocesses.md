# Calling subprocesses

## The concept

A program that runs another program, such as `git`, gets back the same things its own caller gets from it: an exit status, stdout and stderr. Some failures are answers ("no such file at that commit"); others mean the calling code has a bug. The caller has to tell them apart, and it has to stop the child's output from leaking into its own.

### What `subprocess.run` does

A *subprocess* is a child process your program starts and, usually, waits for. `subprocess.run` is the call for every case it can handle ([subprocess § Using the subprocess Module](https://docs.python.org/3.12/library/subprocess.html#using-the-subprocess-module)), in four stages:

1. **Start.** `run(["git", "status"])` takes the child's argv as a list: the program's name, found on `PATH`, then its arguments, passed as given ([subprocess § Frequently Used Arguments](https://docs.python.org/3.12/library/subprocess.html#frequently-used-arguments)). If the program cannot be started, `run` raises.
2. **Wire.** The child inherits the parent's stdin, stdout and stderr unless told otherwise. `capture_output=True` connects stdout and stderr to pipes that Python reads; `text=True` decodes them to `str` instead of `bytes` ([subprocess § run](https://docs.python.org/3.12/library/subprocess.html#subprocess.run)).
3. **Wait.** `run` blocks until the child exits, or until `timeout` seconds pass, when it kills the child and raises `TimeoutExpired`.
4. **Interpret.** `run` returns a `CompletedProcess` with `returncode`, `stdout` and `stderr`; with `check=True` it raises `CalledProcessError` on a nonzero status instead ([subprocess § run](https://docs.python.org/3.12/library/subprocess.html#subprocess.run)). Deciding what the status means is the caller's job.

Reading a file from a repo's last commit, then a file the commit does not have:

```
ok = subprocess.run(["git", "-C", "repo", "cat-file", "blob", "HEAD:a.py"], capture_output=True, text=True)
print(ok)
bad = subprocess.run(["git", "-C", "repo", "cat-file", "blob", "HEAD:nope.py"], capture_output=True, text=True)
print(bad.returncode, bad.stderr.strip())
```

```
CompletedProcess(args=['git', '-C', 'repo', 'cat-file', 'blob', 'HEAD:a.py'], returncode=0, stdout='hi\n', stderr='')
128 fatal: path 'nope.py' does not exist in 'HEAD'
```

The failure came back as data: a status to branch on and git's own explanation. With `check=True` the same call raises instead:

```
CalledProcessError: Command '['git', '-C', 'repo', 'cat-file', 'blob', 'HEAD:nope.py']' returned non-zero exit status 128.
```

**What `os.system` does not do.** `os.system("git -C repo cat-file blob HEAD:nope.py")` runs the line through a shell, lets git write straight to your terminal, and returns an encoded status, not the exit code:

```
fatal: path 'nope.py' does not exist in 'HEAD'
32768
```

32768 is 128 shifted left by eight bits. There is no captured output and no exception, and the shell stages of [How the shell runs a command line](shell-pitfalls.md) apply to every argument. `subprocess` was written to replace it ([subprocess § Replacing os.system()](https://docs.python.org/3.12/library/subprocess.html#replacing-os-system)).

### Rules

**Pass a list, not a shell string.** A list "allows the module to take care of any required escaping and quoting of arguments (e.g. to permit spaces in file names)" ([subprocess § Frequently Used Arguments](https://docs.python.org/3.12/library/subprocess.html#frequently-used-arguments)). `shell=True` brings the shell back, and with it word splitting and, for untrusted input, shell injection ([subprocess § Security Considerations](https://docs.python.org/3.12/library/subprocess.html#security-considerations)):

```
name = "my notes.txt"
subprocess.run(f"wc -c {name}", shell=True)
subprocess.run(["wc", "-c", name])
```

```
wc: my: open: No such file or directory
wc: notes.txt: open: No such file or directory
       0 total
       2 my notes.txt
```

The shell split the name into two words; the list passed it as one.

**A program that cannot start raises, whatever `check` says.** With no child there is no status. `run` raises the error from starting it, most often an `OSError` "when trying to execute a non-existent file" ([subprocess § Exceptions](https://docs.python.org/3.12/library/subprocess.html#exceptions)):

```
$ python -c 'import subprocess; subprocess.run(["no-such-tool", "status"])'
FileNotFoundError: [Errno 2] No such file or directory: 'no-such-tool'
```

Catch `FileNotFoundError` where a missing tool is something the user can fix, and say which tool.

**The child inherits your streams, environment and working directory, so pass what it must not share.** Without `capture_output`, the child writes to the parent's streams:

```
$ python -c 'import subprocess; subprocess.run(["git", "-C", "repo", "cat-file", "blob", "HEAD:nope.py"]); print("result: fine")'
fatal: path 'nope.py' does not exist in 'HEAD'
result: fine
```

A reader of this program's output sees a `fatal:` line next to a result that is fine.

Stdin is inherited too. A child that reads stdin, such as a script asking `input('Password: ')`, stops and waits for whoever is at your terminal. `stdin=subprocess.DEVNULL` gives it an empty input, so the read fails at once:

```
r = subprocess.run(["python3", "-c", "input('Password: ')"], stdin=subprocess.DEVNULL, capture_output=True, text=True)
print(r.returncode, r.stderr.strip().splitlines()[-1])
```

```
1 EOFError: EOF when reading a line
```

The environment and the working directory are the parent's unless `env=` or `cwd=` replaces them; `env=` replaces the whole environment, it does not add to it ([subprocess § Popen constructor](https://docs.python.org/3.12/library/subprocess.html#popen-constructor)). With `GREETING=hi` set in the parent, `sh -c 'echo "[$GREETING]" $(pwd)'` prints `[hi] /…/open`; with `env={"PATH": os.environ["PATH"]}, cwd="/tmp"` it prints `[] /private/tmp`.

**Set a timeout on a child that may hang.** Without one, `run` waits forever. With one, the child is killed and the caller gets an exception it can report:

```
TimeoutExpired: Command '['sleep', '5']' timed out after 1 seconds
```

**`check=False` when a nonzero status is an answer, `check=True` when it is a bug.** If the child can fail for a reason the caller expects, read `returncode` and turn it into a result or a message. If a failure would mean the caller's own logic is wrong, `check=True` makes it raise, and the traceback is the right output ([Actionable errors](actionable-errors.md)).

## In this repo

Every `code` subcommand gets its data by running `git` with `capture_output=True` and `-C <root>`, so git's output never reaches the CLI's own streams and the working directory never matters. The repo's convention: calls whose failure is an answer use `check=False` and come first; calls with `check=True` run only after those checks passed.

### Map

| Call | `check` | A failure means |
|---|---|---|
| `blob_lines`: `git cat-file blob` | `False` | The ref names a missing file; return `None` (`6c3f50b:learning_curve/code.py:L25-30`) |
| `repo_error`: `git rev-parse --git-dir` | `False` | No git, or not a repo; return the reason (`6c3f50b:learning_curve/code.py:L56-64`) |
| `main`: `git rev-parse` on `--rev` | `False` | The user's typo; print git's stderr as a JSON error (`6c3f50b:learning_curve/code.py:L262-269`) |
| `tree`: `git ls-tree` | `True` | A bug: the SHA was resolved already (`6c3f50b:learning_curve/code.py:L86-93`) |
| `history`: `git log` | `True` | A bug, for the same reason (`6c3f50b:learning_curve/code.py:L128-134`) |
| `diff_since`: `git diff` | `True` | A bug: `drift` validated the ref against git first (`6c3f50b:learning_curve/code.py:L39-46`) |

### Traced flow: `code --root /tmp tree` outside a repo

1. **Start.** `main` parses the arguments and, before any subcommand runs, calls `repo_error` (`6c3f50b:learning_curve/code.py:L253`). `repo_error` runs `git -C /tmp rev-parse --git-dir` inside `try`/`except FileNotFoundError`, so a missing git becomes the reason "git not found" (`6c3f50b:learning_curve/code.py:L58-63`).
2. **Wire.** `capture_output=True` keeps git's `fatal:` line out of the CLI's stdout (`6c3f50b:learning_curve/code.py:L59-61`).
3. **Interpret.** git exits 128 and `check=False` leaves that in `returncode`, so `repo_error` returns `/tmp is not a git repository` (`6c3f50b:learning_curve/code.py:L64`).
4. **Report.** `main` prints that reason as a JSON error and returns 1, so `tree` never runs its `check=True` call (`6c3f50b:learning_curve/code.py:L253-254`):

   ```
   $ python -m learning_curve.code --root /tmp tree
         "msg": "/tmp is not a git repository"
   ```

The same pattern guards `--rev`: a bad rev is the user's typo, so `main` resolves it once with `check=False` and returns git's stderr, `fatal: Needed a single revision`, as the error. Every later call receives the resolved SHA, and a `check=True` failure there can only be one nobody expected.

Notes: [`subprocess.run(check=False)` when a nonzero exit is an answer](../../concepts/subprocess-run-check-false-when-a-nonzero-exit-is-an-answer.md), [Catch at each step only the failures that step can raise](../../concepts/catch-at-each-step-only-the-failures-that-step-can-raise.md)

## Footnotes

- A negative `returncode` means a signal ended the child: `-N` for signal `N` ([subprocess § CompletedProcess.returncode](https://docs.python.org/3.12/library/subprocess.html#subprocess.CompletedProcess.returncode)). A child killed with `kill -9` returns `-9`, so treat any nonzero status, not only positive ones, as a failure.
- `test_refs_reports_missing_git` sets `PATH` to empty with `monkeypatch.setenv`, so the `FileNotFoundError` branch runs without uninstalling git (`6c3f50b:tests/test_code.py:L147-151`).
- `blob_lines` uses `git cat-file blob`, not `git show`: `show` prints a directory listing for a tree and exits 0 (`6c3f50b:learning_curve/code.py:L24`).

## Sources

- [subprocess § Popen constructor](https://docs.python.org/3.12/library/subprocess.html#popen-constructor), accessed 2026-12-27
- [subprocess § CompletedProcess.returncode](https://docs.python.org/3.12/library/subprocess.html#subprocess.CompletedProcess.returncode), accessed 2026-12-27
- [subprocess § Using the subprocess Module](https://docs.python.org/3.12/library/subprocess.html#using-the-subprocess-module), accessed 2026-12-27
- [subprocess § Frequently Used Arguments](https://docs.python.org/3.12/library/subprocess.html#frequently-used-arguments), accessed 2026-12-27
- [subprocess § run](https://docs.python.org/3.12/library/subprocess.html#subprocess.run), accessed 2026-12-27
- [subprocess § Replacing os.system()](https://docs.python.org/3.12/library/subprocess.html#replacing-os-system), accessed 2026-12-27
- [subprocess § Security Considerations](https://docs.python.org/3.12/library/subprocess.html#security-considerations), accessed 2026-12-27
- [subprocess § Exceptions](https://docs.python.org/3.12/library/subprocess.html#exceptions), accessed 2026-12-27
