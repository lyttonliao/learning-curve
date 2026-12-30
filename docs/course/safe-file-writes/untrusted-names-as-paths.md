# Untrusted names as paths

## The concept

A program often builds a file path from a name it was given: a user id, an upload's filename, a field in a JSON message. If the name is `../secret`, the path leaves the directory the program meant to write in, and the program reads or overwrites a file it never meant to touch.

### What path traversal is

Path traversal (also called directory traversal) is using a name that, once joined to a base directory, resolves to a location outside it ([OWASP, Path Traversal § Overview](https://owasp.org/www-community/attacks/Path_Traversal#overview); [CWE-22 § Description](https://cwe.mitre.org/data/definitions/22.html#Description)). It takes three steps:

1. **Join.** The code joins a base directory and the name: `base / f"{name}.txt"`.
2. **Resolve.** The operating system resolves the result when the file is opened: each `..` goes up one directory, and each symbolic link (a file that points at another path) is followed.
3. **Open.** The file the operating system found is read or written, wherever it is.

Two kinds of name escape at step 1 or 2. A name with `..` segments climbs out of the base. An absolute name replaces the base altogether: when one segment of a join is absolute, "all previous segments are ignored", in `pathlib` and in `os.path.join` alike ([pathlib § PurePath](https://docs.python.org/3.12/library/pathlib.html#pathlib.PurePath); [os.path § join](https://docs.python.org/3.12/library/os.path.html#os.path.join)).

With `base = Path("data/uploads")` and `data/secret.txt` holding `secret`:

```
'report'     -> data/uploads/report.txt        | resolves to data/uploads/report.txt
'../secret'  -> data/uploads/../secret.txt     | resolves to data/secret.txt
'/etc/hosts' -> /etc/hosts.txt                 | resolves to /private/etc/hosts.txt
```

(On macOS `/etc` is a symbolic link to `/private/etc`, which `resolve()` followed.)

`(base / "../secret.txt").read_text()` returns `secret`. Nothing in the join refused; the path object is just a string with structure.

The fix is to check the name before step 1, so that a bad name raises and nothing is opened. A check that only accepts names of one known shape:

```
ID = re.compile(r"[\w-]+")       # letters, digits, underscore, hyphen
ID.fullmatch("report-7")        # match
ID.fullmatch("../secret")       # None
ID.fullmatch("a/b")             # None
```

No string that passes can hold `/`, `.` or a leading root, so no passing name can climb out or replace the base.

**What `os.path.basename` or stripping `../` does not do.** The tempting fix is to clean the name: remove `../`, or keep only the last path segment. Cleaning changes the input into something you did not check. `"....//secret".replace("../", "")` returns `../secret`: removing one `../` from the middle joined the dots around it into a new one. OWASP's advice is to accept only known-good input and not to sanitize it ([OWASP, Path Traversal § How to protect yourself](https://owasp.org/www-community/attacks/Path_Traversal#how-to-protect-yourself)).

### Rules

**Allow a known shape; reject the rest.** List what a valid name may contain, not what an attack looks like. CWE-22 asks for "stringent allowlists that limit the character set", with no directory separators ([CWE-22 § Potential Mitigations](https://cwe.mitre.org/data/definitions/22.html#Potential_Mitigations)). A blocklist of `..` misses the absolute path, the Windows `\`, and encodings such as `%2e%2e%2f` that a web server decodes later ([OWASP, Path Traversal § Request variations](https://owasp.org/www-community/attacks/Path_Traversal#request-variations)). Where the set of valid names is small, skip names altogether and map the input to one: OWASP's example takes the index `5` from the user, not the language name.

**Match the whole string.** `re.match(r"^[\w-]+$", name)` looks anchored, but `$` "matches the end of the string or just before the newline at the end" ([re § Regular Expression Syntax](https://docs.python.org/3.12/library/re.html#index-2)), so `"report\n"` passes it:

```
'report\n'  fullmatch: False | match ^...$: True
```

`re.fullmatch` succeeds only "if the whole string matches" ([re § fullmatch](https://docs.python.org/3.12/library/re.html#re.fullmatch)). A filename with a trailing newline is a real, different file.

**When the name must be a path, resolve it, then check it is inside.** Some names legitimately hold directories, such as `docs/guide.md` from a config. Then check the result, not the name: `Path.resolve()` makes the path absolute, removes `..` and follows symbolic links ([pathlib § Path.resolve](https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.resolve)), and `is_relative_to` says whether it lies under the base ([pathlib § PurePath.is_relative_to](https://docs.python.org/3.12/library/pathlib.html#pathlib.PurePath.is_relative_to)). Resolve both sides:

```
root = base.resolve()
(base / "report.txt").resolve().is_relative_to(root)         # True
(base / "../secret.txt").resolve().is_relative_to(root)      # False
(base / "sub/../report.txt").resolve().is_relative_to(root)  # True
```

**Check path parts, not string prefixes.** `"/srv/data2/x".startswith("/srv/data")` is `True`, so a prefix check lets a sibling directory through; `Path("/srv/data2/x").is_relative_to("/srv/data")` is `False`, because it compares whole segments. But `is_relative_to` "neither accesses the filesystem nor treats `..` segments specially": `Path("/srv/data/../etc").is_relative_to("/srv/data")` is `True`. It is only safe on a resolved path. CWE-22's own example is this mistake: a path accepted for starting with `/safe_dir/`, then `/safe_dir/../important.dat` deleted ([CWE-22 § Demonstrative Examples](https://cwe.mitre.org/data/definitions/22.html#Demonstrative_Examples)).

**Check once, where the path is built.** Put the check in the one function that turns a name into a path, and have it raise. Then every caller, now and later, gets the check, and a caller cannot use the name as a path without passing it.

## In this repo

Two names from outside the program become filenames: the `session_id` that Claude Code sends the SessionEnd hook on stdin, and the `updates` slug an LLM writes into a notes payload. Both are checked against an allowlist before any path is built, and neither needs directories, so neither is resolved.

### Map

| Code | Job |
|---|---|
| `course._SESSION_ID` | The allowlist for session ids, `[\w-]+` (`6c3f50b:learning_curve/course.py:L18`) |
| `course.transcript_path` | The one function that turns a session id into a path; raises `ValueError` on a bad id (`6c3f50b:learning_curve/course.py:L116-124`) |
| `models.Slug` | The allowlist for note slugs, words joined by single hyphens (`6c3f50b:learning_curve/models.py:L17`) |
| `Concept.updates` | The LLM-written field typed `Slug` (`6c3f50b:learning_curve/models.py:L184`) |
| `cli.session_markers` | Reports a bad `--session` as a `value_error` on `--session` (`6c3f50b:learning_curve/cli.py:L47-50`) |

### Traced flow: a session id from the hook to a file

1. **Untrusted input.** `session_end` reads `session_id` from the hook's JSON payload (`6c3f50b:learning_curve/course.py:L205`).
2. **Check.** It asks `transcript_path` for the destination. `fullmatch` rejects any id with a character outside `[\w-]`, so `../evil` and `a/b` raise before a byte is read or written (`6c3f50b:learning_curve/course.py:L122-123`):

   ```
   if not _SESSION_ID.fullmatch(session_id):  # it becomes a filename: block "../x"
       raise ValueError(f"bad session_id: {session_id!r}")
   ```

3. **Join.** Only a passing id is joined to `.course/transcripts/` (`6c3f50b:learning_curve/course.py:L124`).
4. **Open.** `shutil.copyfile` writes the transcript copy there (`6c3f50b:learning_curve/course.py:L206`).

The check first lived in `session_end` alone. Commit `de67b65` moved it into `transcript_path`, so `notes --session` and the reader of a transcript's start time (`6c3f50b:learning_curve/course.py:L159`) get it too; a test pins the rejection (`6c3f50b:tests/test_course.py:L62-68`).

The `updates` slug takes the other route to the same rule. `plan_concept` joins it straight to `docs/concepts/` (`6c3f50b:learning_curve/concept.py:L99`), so the check runs earlier: Pydantic validates the payload against `Slug` before `plan_concept` sees it, and `../secrets` fails there (`6c3f50b:tests/test_models.py:L261-262`). The pattern is exactly what `slugify` produces (`6c3f50b:learning_curve/text.py:L10-14`), so a valid `updates` names a file `notes` could have written.

Notes: [Validate an id before it becomes a filename](../../concepts/validate-an-id-before-it-becomes-a-filename.md), [Normalize a slug again after truncating it](../../concepts/normalize-a-slug-again-after-truncating-it.md), [`re.fullmatch` rejects trailing junk that `re.match` lets through](../../concepts/regex-dispatch-table-with-fullmatch.md)

## Footnotes

- `[\w-]` in a `str` pattern matches Unicode letters and digits too, such as `é`; that is safe for a filename but not ASCII-only. `Slug` uses `[a-z0-9]` instead.
- `Slug` is a Pydantic `pattern`, which runs on the Rust `regex` engine by default ([Pydantic, Configuration § regex_engine](https://docs.pydantic.dev/latest/api/config/#pydantic.config.ConfigDict.regex_engine)); there `$` does not accept a trailing newline, so `"use-uv\n"` fails `Slug` even with `^...$`.
- `payload["transcript_path"]`, the file copied from, also comes from the hook (`6c3f50b:learning_curve/course.py:L206`). It is only read, and only Claude Code writes the payload; it is not checked.
- A check on a resolved path can go stale if someone swaps a directory for a symbolic link before the open; see [Check-then-act races](check-then-act-races.md).
- Archives are a common source of untrusted names: from 3.12, `tarfile` extraction takes `filter="data"`, which refuses members that would land outside the destination ([tarfile § Extraction filters](https://docs.python.org/3.12/library/tarfile.html#tarfile-extraction-filter)).

## Sources

- [OWASP, Path Traversal § Overview](https://owasp.org/www-community/attacks/Path_Traversal#overview), accessed 2026-12-29
- [OWASP, Path Traversal § How to protect yourself](https://owasp.org/www-community/attacks/Path_Traversal#how-to-protect-yourself), accessed 2026-12-29
- [OWASP, Path Traversal § Request variations](https://owasp.org/www-community/attacks/Path_Traversal#request-variations), accessed 2026-12-29
- [CWE-22: Improper Limitation of a Pathname to a Restricted Directory § Description](https://cwe.mitre.org/data/definitions/22.html#Description), accessed 2026-12-29
- [CWE-22 § Potential Mitigations](https://cwe.mitre.org/data/definitions/22.html#Potential_Mitigations), accessed 2026-12-29
- [CWE-22 § Demonstrative Examples](https://cwe.mitre.org/data/definitions/22.html#Demonstrative_Examples), accessed 2026-12-29
- [pathlib § PurePath](https://docs.python.org/3.12/library/pathlib.html#pathlib.PurePath), accessed 2026-12-29
- [pathlib § Path.resolve](https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.resolve), accessed 2026-12-29
- [pathlib § PurePath.is_relative_to](https://docs.python.org/3.12/library/pathlib.html#pathlib.PurePath.is_relative_to), accessed 2026-12-29
- [os.path § join](https://docs.python.org/3.12/library/os.path.html#os.path.join), accessed 2026-12-29
- [re § Regular Expression Syntax](https://docs.python.org/3.12/library/re.html#index-2), accessed 2026-12-29
- [re § fullmatch](https://docs.python.org/3.12/library/re.html#re.fullmatch), accessed 2026-12-29
- [Pydantic, Configuration § regex_engine](https://docs.pydantic.dev/latest/api/config/#pydantic.config.ConfigDict.regex_engine), accessed 2026-12-29
- [tarfile § Extraction filters](https://docs.python.org/3.12/library/tarfile.html#tarfile-extraction-filter), accessed 2026-12-29
