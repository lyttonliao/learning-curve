# Testing a CLI in-process

## The concept

A command-line tool's behavior is its exit status, what it prints, and what it does with its arguments and stdin. Testing that by spawning a process per test works, but each test pays a Python start-up, and nothing the test patches reaches the child process.

### What an in-process CLI test is

Seen from inside, a CLI is a function: it takes an argument list and stdin, and gives back an exit status, stdout and stderr. An in-process test calls that function directly, in the test's own Python process. That needs the code shaped so each of the five is reachable from Python: `main(argv)` takes the list as a parameter and *returns* the status, instead of calling `sys.exit`, which raises `SystemExit` ([sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit)). One line joins it to the shell: `if __name__ == "__main__": sys.exit(main(sys.argv[1:]))`. A test then runs in four stages:

1. **Feed.** Build the input: `argv` as a list of strings, stdin replaced with `monkeypatch.setattr("sys.stdin", io.StringIO(text))`, input files in `tmp_path`.
2. **Call.** `main(argv)` runs and returns the status.
3. **Read.** `capsys.readouterr()` returns what was printed, as `.out` and `.err` ([How to capture stdout/stderr output § Accessing captured output](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function)).
4. **Exit.** Only the `__main__` line turns the status into a process exit; the test never runs it, which is why it should be one line.

A tool that upper-cases a file or stdin, and its test:

```
def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="tool")
    parser.add_argument("file", nargs="?")
    args = parser.parse_args(argv)
    text = open(args.file).read() if args.file else sys.stdin.read()
    if not text:
        print("empty input", file=sys.stderr)
        return 1
    print(text.upper(), end="")
    return 0

def test_empty(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO(""))
    assert main([]) == 1
    assert capsys.readouterr().err == "empty input\n"
```

```
test_tool.py::test_empty PASSED
```

The same call through a `main` that exits instead of returning:

```
def main_exits(argv: list[str]) -> None:
    sys.exit(main(argv))

def test_exits(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO(""))
    assert main_exits([]) == 1
```

```
>       sys.exit(main(argv))
E       SystemExit: 1
----------------------------- Captured stderr call -----------------------------
empty input
```

The command did what it should, printed its error and chose status 1, and the test still failed: `SystemExit` ended the test before the `assert` ran.

**What `subprocess.run` costs.** `subprocess.run([sys.executable, "tool.py"], input="ab\n", capture_output=True, text=True)` tests the whole command, `__main__` line included, and returns the status and output as text ([subprocess § Using the subprocess module](https://docs.python.org/3/library/subprocess.html#using-the-subprocess-module)). With `--durations`, that test's call took 0.03s against 0.00s in-process for the same input; and a `monkeypatch` in the test does not reach the child, which is a separate process. Spawn a few tests for the wiring; call `main` for the rest.

### Rules

**Status: assert on what `main` returns (call).** `assert main([]) == 1` is the whole check; no `SystemExit` to catch.

**Output: `readouterr()` takes what was captured since the last call (read).** Each call returns the output since the one before, so a test can run several commands and check each one's output alone:

```
monkeypatch.setattr("sys.stdin", io.StringIO("ab\n"))
main([])
assert capsys.readouterr().out == "AB\n"
assert capsys.readouterr().out == ""
```

Both asserts pass.

**Input: stdin is empty unless the test replaces it (feed).** During a test pytest sets stdin to an object that fails on any read, so a test never hangs waiting for a keyboard ([§ Default stdout/stderr/stdin capturing behaviour](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#default-stdout-stderr-stdin-capturing-behaviour)). `main([])` with no patch:

```
E       OSError: pytest: reading from stdin while output is captured!  Consider using `-s`.
```

**Input: `argv` decides whether stdin is read at all (feed).** `argv` holds what a user types after the command, such as a path, not the payload. A command that reads a file when given one leaves the fake stdin unread:

```
(tmp_path / "f.txt").write_text("from file\n")
monkeypatch.setattr("sys.stdin", io.StringIO("from stdin\n"))
main([str(tmp_path / "f.txt")])
assert capsys.readouterr().out == "FROM STDIN\n"
```

```
E       AssertionError: assert 'FROM FILE\n' == 'FROM STDIN\n'
```

**Usage errors still exit (exit).** `argparse` handles a bad argument list itself, with `sys.exit(2)`, before `main` reaches its own `return`. `main(["a", "b"])`:

```
E       SystemExit: 2
----------------------------- Captured stderr call -----------------------------
usage: tool [-h] [file]
tool: error: unrecognized arguments: b
```

A test of one wraps the call in `with pytest.raises(SystemExit) as exc:` and checks `exc.value.code == 2`.

## In this repo

Every CLI test calls `main` in-process; no test spawns a CLI, and `subprocess` appears only to drive git (`6c3f50b:tests/test_code.py:L22-29`, `6c3f50b:tests/test_code.py:L217`). The convention that makes it work: **entry points return an exit code; only `__main__` exits** ([ADR 0004](../../decisions/0004-cli-entry-points-return-an-exit-code-only-main-exits.md)). The problem: `validate` needed exit codes, and its tests needed to check them. The options: `main(argv)` returns an `int`, or `main` calls `sys.exit` at each failure. The choice: return, so "tests stay plain asserts and need no process", with `argparse` usage errors as the one exit left. Every CLI ends with the same line: `sys.exit(main(sys.argv[1:]))` (`6c3f50b:learning_curve/notes.py:L81-82`).

### Map

| Command | In-process tests | Code |
|---|---|---|
| `validate` | `run` helper: `main`, then stdout as JSON | `6c3f50b:tests/test_validate.py:L14-17` |
| `course session-end` | Fake stdin, check the queue and stderr | `6c3f50b:tests/test_course.py:L144-172` |
| `notes`, `adr`, `code` | Same pattern | `tests/test_notes.py`, `tests/test_adr.py`, `tests/test_code.py` |

### Traced flow: `validate` reads a payload from stdin

`test_valid_stdin` (`6c3f50b:tests/test_validate.py:L37-44`):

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

1. **Feed.** `seed_transcript` writes the transcript the payload cites into `tmp_path`; stdin becomes the JSON of a passing decision. `argv` names no file, so `validate` reads stdin, and `--root` points every file the CLI touches at `tmp_path`, so the test never reads or writes the real repo.
2. **Call.** `run` calls `main(argv)` (`6c3f50b:tests/test_validate.py:L16`), which returns an `int` per ADR 0004.
3. **Read.** `run` parses what `main` printed: `json.loads(capsys.readouterr().out)` (`6c3f50b:tests/test_validate.py:L17`). The test asserts status 0 and that the printed decision equals the input.
4. **Exit.** Not run; `validate`'s `__main__` line is the one part this test leaves out.

The same shape tests the hook's fail-open contract: fake stdin with a missing transcript, call `main(["session-end"])`, assert it did not raise and that stderr starts with an ISO timestamp (`6c3f50b:tests/test_course.py:L154-164`).

Notes: [Test a CLI's streams with `capsys` and `monkeypatch`](../../concepts/test-a-cli-s-streams-with-capsys-and-monkeypatch.md), [`main(argv) -> int` makes a CLI testable in-process](../../concepts/main-argv-int-makes-a-cli-testable-in-process.md), [Keep only one call that can raise inside `pytest.raises`](../../concepts/keep-only-one-call-that-can-raise-inside-pytest-raises.md), [`pytest.raises(match=)` searches the message as a regex](../../concepts/pytest-raises-match-searches-the-message-as-a-regex.md)

## Footnotes

- Every command except `transcript` takes `--root`, defaulting to `Path.cwd()` (`6c3f50b:learning_curve/notes.py:L28`); tests point it at `tmp_path`.

## Sources

- [sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit), accessed 2026-12-18
- [How to capture stdout/stderr output § Accessing captured output from a test function](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function), accessed 2026-12-24
- [How to capture stdout/stderr output § Default stdout/stderr/stdin capturing behaviour](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#default-stdout-stderr-stdin-capturing-behaviour), accessed 2026-12-27
- [subprocess § Using the subprocess module](https://docs.python.org/3/library/subprocess.html#using-the-subprocess-module), accessed 2026-12-27
