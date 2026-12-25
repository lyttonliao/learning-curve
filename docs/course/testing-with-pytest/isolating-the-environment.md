# Isolating the environment

## The concept

A test that passes on your machine and fails in CI, or on a colleague's laptop, read something it never set: your git config, your `PATH`, a module-level setting another test changed.

Code reads process-wide state at the moment it runs: environment variables, config files found through them (git reads `~/.gitconfig` and `/etc/gitconfig` on every command), and module globals, looked up by name at each call. A test controls only the state it replaces, and `monkeypatch` replaces it for one test and restores it after ([How to monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments)). In a brand-new repo, under a home directory whose `.gitconfig` turns on commit signing, as many developers' do:

```
$ git init -q repo && echo x > repo/a.py && git -C repo add a.py
$ git -C repo commit -qm seed
error: gpg failed to sign the data:
(no gpg output)
fatal: failed to write commit object
```

The repo had no config of its own. The signing came from the user's global file, which every git command in a test reads too.

**Config files: point git at none.** `GIT_CONFIG_GLOBAL=/dev/null` stops git reading `~/.gitconfig`, and `GIT_CONFIG_NOSYSTEM=1` stops it reading the system file ([git § GIT_CONFIG_GLOBAL](https://git-scm.com/docs/git#Documentation/git.txt-GITCONFIGGLOBAL)). The same commit then needs an identity, which also came from the global file. Without one, git guesses from the OS account:

```
$ GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git -C repo var GIT_AUTHOR_IDENT
<full name> <<user>@<host>.lan> 1798150711 -0500
```

That guess differs per machine, and git refuses to commit where it cannot make one. Pass the identity on the command line: `git -c user.name=t -c user.email=t@example.com commit`.

**Module globals: patch the name the code looks up.** `from writer import write` binds a second name, `cli.write`, to the same function. Patching `writer.write` changes only the first name ([unittest.mock § Where to patch](https://docs.python.org/3/library/unittest.mock.html#where-to-patch)):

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
E   AssertionError: assert 'wrote' == 'fake'
```

`main` looked up `write` in its own module, `cli`, and found the real function. `monkeypatch.setattr(cli, "write", ...)` passes.

**The same lookup makes a module constant a lever.** A branch that needs costly input, such as text over a size cap, is reachable by shrinking the cap. `write` reads `writer.LIMIT` at each call, so `monkeypatch.setattr(writer, "LIMIT", 3)` makes `cli.main("long")` return `"too long"`, and a test that runs next still sees `LIMIT == 100`. Code that copied the value at import, with `from writer import LIMIT`, would not see the patch.

**Environment variables: an empty `PATH` hides every program.** A test cannot uninstall git, but `monkeypatch.setenv("PATH", "")` leaves the process nowhere to find it:

```
monkeypatch.setenv("PATH", "")
subprocess.run(["git", "--version"])
```

```
E   FileNotFoundError: [Errno 2] No such file or directory: 'git'
```

That is the branch a user without git hits, reached on a machine that has it.

This repo builds every test commit through one helper that does both config steps: `env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}` (`6c3f50b:tests/test_code.py:L21`).

## In this repo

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

1. `notes` imports the writer into its own namespace: `from learning_curve.concept import plan_concept, write_concept` (`6c3f50b:learning_curve/notes.py:L12`).
2. The test defines a stand-in that calls the real writer, then writes the second note's file, as another session would (`6c3f50b:tests/test_notes.py:L143-146`):

   ```
   def write_then_race(concept: Concept, root: Path) -> Path:
       path = write_concept(concept, root)
       taken.write_text("another session wrote this")  # lands between pre-flight and write
       return path
   ```

3. It patches the name `main` calls, `learning_curve.notes.write_concept` (`6c3f50b:tests/test_notes.py:L148`). Patching `learning_curve.concept.write_concept` would leave `main` calling the real writer, and the race would never happen.
4. `run` passes two notes. Pre-flight finds both free; the first write lands, the stand-in takes the second's path, and the real writer refuses it. `main` catches the error and reports it as `note_conflict` at index 1, with the paths already written (`6c3f50b:learning_curve/notes.py:L66-75`).
5. The test asserts that type, the index, the written path, and that the other session's file is untouched (`6c3f50b:tests/test_notes.py:L149-154`).

## Footnotes

- `monkeypatch.setattr("learning_curve.adr.next_number", ...)` takes a dotted import path as a string, and pytest imports the module itself ([API reference § MonkeyPatch.setattr](https://docs.pytest.org/en/stable/reference/reference.html#pytest.MonkeyPatch.setattr)) (`6c3f50b:tests/test_adr.py:L88`).

## Sources

- [How to monkeypatch/mock modules and environments](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments), accessed 2026-12-24
- [git § GIT_CONFIG_GLOBAL](https://git-scm.com/docs/git#Documentation/git.txt-GITCONFIGGLOBAL), accessed 2026-12-24
- [unittest.mock § Where to patch](https://docs.python.org/3/library/unittest.mock.html#where-to-patch), accessed 2026-12-24
- [API reference § MonkeyPatch.setattr](https://docs.pytest.org/en/stable/reference/reference.html#pytest.MonkeyPatch.setattr), accessed 2026-12-24
