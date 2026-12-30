# Isolating the environment

## The concept

A test that passes on your machine and fails in CI, or passes alone and fails after another test, read something it never set: your git config, an environment variable, a module setting another test changed.

### What isolation is

A test is isolated when its result depends only on what it arranges. Code reads more than its arguments: environment variables, config files found through them or through the home directory, the working directory, and module attributes it looks up by name at each call. All of that is process-wide, so it comes from the machine, or from whichever test ran before. Isolating a test takes four stages:

1. **Find** the state the code reads that the test did not set.
2. **Replace** it for this test only, with pytest's `monkeypatch` fixture: `setenv` and `delenv` for environment variables, `setattr` for module attributes, `chdir` for the working directory ([How to monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments)).
3. **Act.** The code under test runs against the replacement.
4. **Restore.** When the test ends, `monkeypatch` undoes every change it made, so the next test sees the original.

Code that reads one environment variable, tested twice, setting it with `monkeypatch`:

```
# settings.py
def mode() -> str:
    return os.environ.get("APP_MODE", "prod")

# test_env_mp.py
def test_debug_mode(monkeypatch):
    monkeypatch.setenv("APP_MODE", "debug")
    assert mode() == "debug"

def test_default_mode():
    assert mode() == "prod"
```

```
test_env_mp.py::test_debug_mode PASSED
test_env_mp.py::test_default_mode PASSED
```

The same first test with `os.environ["APP_MODE"] = "debug"` skips stage 4, and the second test fails, though nothing in it changed:

```
test_env.py::test_debug_mode PASSED
test_env.py::test_default_mode FAILED
E       AssertionError: assert 'debug' == 'prod'
```

Run alone, `pytest test_env.py::test_default_mode` passes. A test that fails only after another test is the mark of a leak.

**What `mock.patch` adds and leaves out.** `unittest.mock.patch` replaces a name too, and undoes it when its `with` block or decorated function exits; with no replacement given, it puts in a `MagicMock` that records its calls ([unittest.mock § patch](https://docs.python.org/3/library/unittest.mock.html#unittest.mock.patch)). Its undo is tied to the block, not the test, and it has no `setenv` or `chdir`. Both follow the same rule for which name to replace (the second rule below).

### Rules

**Config files: point the tool at none (find, replace).** Many tools read per-user config from the home directory on every run. git reads `~/.gitconfig`, so a developer's `commit.gpgsign = true` reaches every commit a test makes. In a fresh repo, under a home directory with that setting and no gpg:

```
$ git init -q repo && echo x > repo/a.py && git -C repo add a.py
$ git -C repo commit -qm seed
error: cannot run gpg: No such file or directory
error: gpg failed to sign the data:
(no gpg output)
fatal: failed to write commit object
```

`GIT_CONFIG_GLOBAL=/dev/null` stops git reading the user's file ([git § GIT_CONFIG_GLOBAL](https://git-scm.com/docs/git#Documentation/git.txt-GITCONFIGGLOBAL)), and `GIT_CONFIG_NOSYSTEM=1` the system one ([git § GIT_CONFIG_NOSYSTEM](https://git-scm.com/docs/git#Documentation/git.txt-GITCONFIGNOSYSTEM)). The commit's author name and email came from the same file, so pass them on the command line: `git -c user.name=t -c user.email=t@example.com commit -qm seed` then succeeds.

**Patch the name the code looks up, not where it is defined (replace).** `from writer import write` binds a second name, `cli.write`, to the same function. Replacing `writer.write` changes only the first name ([unittest.mock § Where to patch](https://docs.python.org/3/library/unittest.mock.html#where-to-patch)):

```
# cli.py
from writer import write

def main(text: str) -> str:
    return write(text)

# test
monkeypatch.setattr(writer, "write", lambda text: "fake")
assert cli.main("x") == "fake"
```

```
E       AssertionError: assert 'wrote' == 'fake'
```

`main` looked up `write` in its own module, `cli`, and found the real function. `monkeypatch.setattr(cli, "write", ...)` passes.

**A module constant read at call time is a lever (replace, restore).** A branch that needs costly input, such as text over a size cap, is reachable by shrinking the cap. `write` reads `writer.LIMIT` at each call, so `monkeypatch.setattr(writer, "LIMIT", 3)` makes `cli.main("long")` return `"too long"`, and a test that runs next still sees `LIMIT == 100`. Code that copied the value at import, with `from writer import LIMIT`, would not see the patch.

**An empty `PATH` hides every program (replace).** A test cannot uninstall git, but `monkeypatch.setenv("PATH", "")` leaves the process nowhere to find it:

```
monkeypatch.setenv("PATH", "")
subprocess.run(["git", "--version"])
```

```
E       FileNotFoundError: [Errno 2] No such file or directory: 'git'
```

That is the branch a user without git hits, reached on a machine that has it.

## In this repo

The suite isolates tests from the developer's machine and from each other, and reaches failure paths a real run rarely produces. Its convention: every test commit goes through one helper, `commit_file`, which runs git with `env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}` and a `-c` identity (`6c3f50b:tests/test_code.py:L20-21`).

### Map

| Patch | Test | Reaches |
|---|---|---|
| Empty global and system git config, `-c` identity | `commit_file` (`6c3f50b:tests/test_code.py:L15-30`) | a commit that works on any machine; commit `5209ea9` names the signing, hook and template risks |
| `PATH` set to `""` | `test_refs_reports_missing_git`, `test_main_reports_missing_git` (`6c3f50b:tests/test_code.py:L147-151`, `6c3f50b:tests/test_code.py:L170-179`) | the `git not found` error |
| `code._MAX_CHARS` shrunk to 20 or 5 | `test_files_rejects_past_cap`, `test_history_pages_at_commit_boundaries` (`6c3f50b:tests/test_code.py:L66-70`, `6c3f50b:tests/test_code.py:L236-249`) | the output cap and paging, on a 10-line file |
| `learning_curve.adr.next_number` | `test_write_adr_never_overwrites` (`6c3f50b:tests/test_adr.py:L84-91`) | the number collision a race between two writers would cause |
| `learning_curve.notes.write_concept` | `test_note_taken_after_preflight_reports_partial_write` (`6c3f50b:tests/test_notes.py:L137-154`) | a note taken between pre-flight and write |

### Traced flow: a note taken after pre-flight

`notes` checks every note before writing any, so a payload writes all its notes or none ([ADR 0050](../../decisions/0050-a-pre-flight-pass-makes-a-notes-payload-all-or-nothing-not-a.md)). The problem: a payload `[A, B]` whose B was taken wrote A, then failed. The options: a pre-flight pass, or a staged write that can be undone. The choice: pre-flight, which leaves one gap, "a concurrent edit" between the check and the write (`6c3f50b:docs/decisions/0050-a-pre-flight-pass-makes-a-notes-payload-all-or-nothing-not-a.md:L26`). The test makes that gap happen on demand.

1. **Find.** The state is the disk between two steps of `main`, which no input controls. The lever is the writer, which `notes` imports into its own namespace: `from learning_curve.concept import plan_concept, write_concept` (`6c3f50b:learning_curve/notes.py:L12`).
2. **Replace.** The test defines a stand-in that calls the real writer, then writes the second note's file, as another session would (`6c3f50b:tests/test_notes.py:L143-146`):

   ```
   def write_then_race(concept: Concept, root: Path) -> Path:
       path = write_concept(concept, root)
       taken.write_text("another session wrote this")  # lands between pre-flight and write
       return path
   ```

   It patches the name `main` looks up, `learning_curve.notes.write_concept` (`6c3f50b:tests/test_notes.py:L148`). Patching `learning_curve.concept.write_concept` would leave `main` calling the real writer, and the race would never happen.
3. **Act.** `run` passes two notes. Pre-flight finds both free; the first write lands, the stand-in takes the second's path, and the real writer refuses it. `main` catches the error and reports it as `note_conflict` at index 1, with the paths already written (`6c3f50b:learning_curve/notes.py:L66-75`). The test asserts that type, the index, the written path, and that the other session's file is untouched (`6c3f50b:tests/test_notes.py:L149-154`).
4. **Restore.** `monkeypatch` puts the real `write_concept` back when the test ends; every file it touched was in `tmp_path`.

Notes: [Point a test's git at empty global and system config](../../concepts/point-a-test-s-git-at-empty-global-and-system-config.md), [Monkeypatch a module constant or `PATH` to reach a hard-to-produce branch](../../concepts/monkeypatch-a-module-constant-or-path-to-reach-a-hard-to-pro.md), [Patch a name where it is looked up, not where it is defined](../../concepts/patch-a-name-where-it-is-looked-up-not-where-it-is-defined.md)

## Footnotes

- `monkeypatch.setattr("learning_curve.adr.next_number", ...)` takes a dotted import path as a string, and pytest imports the module itself ([API reference § MonkeyPatch.setattr](https://docs.pytest.org/en/stable/reference/reference.html#pytest.MonkeyPatch.setattr)) (`6c3f50b:tests/test_adr.py:L88`).

## Sources

- [How to monkeypatch/mock modules and environments](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments), accessed 2026-12-24
- [unittest.mock § patch](https://docs.python.org/3/library/unittest.mock.html#unittest.mock.patch), accessed 2026-12-27
- [unittest.mock § Where to patch](https://docs.python.org/3/library/unittest.mock.html#where-to-patch), accessed 2026-12-24
- [git § GIT_CONFIG_GLOBAL](https://git-scm.com/docs/git#Documentation/git.txt-GITCONFIGGLOBAL), accessed 2026-12-24
- [git § GIT_CONFIG_NOSYSTEM](https://git-scm.com/docs/git#Documentation/git.txt-GITCONFIGNOSYSTEM), accessed 2026-12-27
- [API reference § MonkeyPatch.setattr](https://docs.pytest.org/en/stable/reference/reference.html#pytest.MonkeyPatch.setattr), accessed 2026-12-24
