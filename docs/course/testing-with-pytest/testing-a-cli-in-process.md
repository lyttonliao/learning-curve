# Testing a CLI in-process

## The concept

A CLI test needs three things from the act: the exit status, what the command printed, and a way to feed it input. Spawning a process for each test gets all three, as text, at the cost of a Python start-up per test.

Seen from inside, a CLI is a function: it takes an argument list and stdin, and gives back an exit status, stdout and stderr. A test can call it as one, if the code is shaped so each of those five is reachable from Python. `main(argv)` takes the list as a parameter; it *returns* the status instead of calling `sys.exit`, which raises `SystemExit` ([sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit)); `capsys` holds what it printed; `monkeypatch` swaps `sys.stdin`. One `if __name__ == "__main__": sys.exit(main(sys.argv[1:]))` line joins it to the shell. Call a version that exits instead:

```
def main_exits(argv: list[str]) -> None:
    sys.exit(main(argv))

def test_exits(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO(""))
    assert main_exits([]) == 1
```

```
    sys.exit(main(argv))
E   SystemExit: 1
----------------------------- Captured stderr call -----------------------------
empty input
```

The command did what it should, printed its error and chose status 1, and the test still failed: `SystemExit` ended the test before the `assert` ran.

**Status: assert on what `main` returns.** With `main` returning, `assert main([]) == 1` passes, and `capsys.readouterr().err == "empty input\n"` checks the message.

**Output: `readouterr()` takes what was captured so far.** Each call returns the output since the last one ([How to capture stdout/stderr output § Accessing captured output](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function)), so a test can run several commands and check each one's output alone:

```
monkeypatch.setattr("sys.stdin", io.StringIO("ab\n"))
main([])
assert capsys.readouterr().out == "AB\n"
assert capsys.readouterr().out == ""
```

Both asserts pass.

**Input: `argv` decides whether stdin is read at all.** `capsys` does not touch stdin; `monkeypatch.setattr("sys.stdin", io.StringIO(text))` fakes it ([How to monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments)). `argv` holds what a user types after the command, such as a path, not the payload. A command that reads a file when given one leaves the fake stdin unread:

```
monkeypatch.setattr("sys.stdin", io.StringIO("from stdin\n"))
main([str(tmp_path / "f.txt")])
assert capsys.readouterr().out == "FROM STDIN\n"
```

```
E   AssertionError: assert 'FROM FILE\n' == 'FROM STDIN\n'
```

**Usage errors still exit.** `argparse` handles a bad argument list itself, with `sys.exit(2)`, before `main` reaches its own `return`:

```
E   SystemExit: 2
----------------------------- Captured stderr call -----------------------------
usage: tool [-h] [file]
tool: error: unrecognized arguments: b
```

A test of one wraps the call in `pytest.raises(SystemExit)`.

What stays untested in process is the `__main__` line, which is why it should be one line. Every CLI in this repo ends with it: `sys.exit(main(sys.argv[1:]))` (`6c3f50b:learning_curve/notes.py:L81-82`).

## In this repo

### Map

| Command | In-process tests | Code |
|---|---|---|
| `validate` | `run` helper: `main`, then stdout as JSON | `d5c19cd:tests/test_validate.py:L14-17` |
| `course session-end` | Fake stdin, check the queue and stderr | `d5c19cd:tests/test_course.py:L144-172` |
| `notes`, `adr`, `code` | Same pattern | `tests/test_notes.py`, `tests/test_adr.py`, `tests/test_code.py` |

No test spawns a CLI. `subprocess` appears only to build git repos (`d5c19cd:tests/test_code.py:L13-18`).

### Traced flow: `validate` reads a payload from stdin

1. The test replaces stdin and calls `main` through `run` (`d5c19cd:tests/test_validate.py:L37-44`):

   ```
   def test_valid_stdin(
       tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
   ) -> None:
       seed_transcript(tmp_path)
       monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(GOOD)))
       code, out = run(["--session", "abc-123", "--root", str(tmp_path)], capsys)
       assert code == 0
       assert out == GOOD
   ```

2. `run` calls `main(argv)` and parses what it printed (`d5c19cd:tests/test_validate.py:L14-17`):

   ```
   def run(argv: list[str], capsys: pytest.CaptureFixture[str]) -> tuple[int, Any]:
       """Call `main(argv)` and return (exit code, printed stdout parsed as JSON)."""
       code = main(argv)
       return code, json.loads(capsys.readouterr().out)
   ```

   This works because `main` returns an `int`. Decision: **entry points return an exit code; only `__main__` exits** ([ADR 0004](../../decisions/0004-cli-entry-points-return-an-exit-code-only-main-exits.md)): a test asserts `main([...]) == 1` and needs no process.

3. `--root` points every file the CLI touches at `tmp_path`, so the test never reads or writes the real repo.

The same shape tests the hook's fail-open contract: fake stdin with a missing transcript, call `main(["session-end"])`, assert it did not raise and that stderr starts with an ISO timestamp (`d5c19cd:tests/test_course.py:L154-164`).

## Footnotes

- Every command except `transcript` takes `--root`, defaulting to `Path.cwd()` (`d5c19cd:learning_curve/notes.py:L27`); tests point it at `tmp_path`.

## Sources

- [sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit), accessed 2026-12-18
- [How to capture stdout/stderr output § Accessing captured output from a test function](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function), accessed 2026-12-24
- [How to monkeypatch/mock modules and environments](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments), accessed 2026-12-24
