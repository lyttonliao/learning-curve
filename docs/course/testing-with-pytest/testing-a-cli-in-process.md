# Testing a CLI in-process

## The concept

A CLI can be tested two ways. **Out of process**: spawn `python -m tool args` with `subprocess`, read its stdout and exit status. **In process**: import the module and call `main(argv)` directly. Out of process tests what a user runs, including the interpreter start and the `__main__` block, at the cost of a process per test and output that is only text. In process is fast, and a test can assert on the return value and patch anything the code reads.

In-process testing needs the CLI shaped for it:

- `main` takes `argv` as a parameter instead of reading `sys.argv`.
- `main` **returns** the exit code instead of calling `sys.exit`, which raises `SystemExit` ([sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit)).
- Input that comes from stdin can be replaced with `monkeypatch.setattr("sys.stdin", io.StringIO(...))`, and output read with `capsys.readouterr()` ([How to monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments), [§ Accessing captured output](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function)).

What stays untested in process: the one `if __name__ == "__main__":` line, which is why it should be one line.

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

- `argparse` usage errors still raise `SystemExit(2)`; a test for one wraps the call in `pytest.raises(SystemExit)`.
- Every command except `transcript` takes `--root`, defaulting to `Path.cwd()` (`d5c19cd:learning_curve/notes.py:L27`); tests point it at `tmp_path`.

## Sources

- [sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit), accessed 2026-12-18
- [How to monkeypatch/mock modules and environments](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments), accessed 2026-12-18
- [How to capture stdout/stderr output § Accessing captured output from a test function](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function), accessed 2026-12-18
