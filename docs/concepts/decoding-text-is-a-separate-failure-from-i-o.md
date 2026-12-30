---
title: "Decoding text is a separate failure from I/O"
kind: "debug"
category: "Building CLIs"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`validate`, `adr`, `notes`, `transcript` and `code refs` read input files as text: 5 of 17.", "grade": 2}, "gap_cost": {"reason": "Binary input escapes `except OSError` and prints a traceback, or is reported as a bad `--session`; seen on the first such input, fixed in one line.", "grade": 1}, "centrality": {"reason": "A detail inside error handling for file input.", "grade": 1}, "level": {"reason": "UnicodeDecodeError is a ValueError, not an OSError; exception-hierarchy gotcha.", "grade": 1}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6", "f75bdf11-09f0-4a05-a974-ea9414f29c3e", "f7710491-3143-44c8-b144-6ad569bbbbbd"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L135"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L158"}, {"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L122-135"}, {"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L801"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L177"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L267-277"}, {"kind": "commit", "ref": "d5ceca0"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L203-215"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L195-201"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L78-81"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L32-33"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L47-55"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L49"}]
tags: ["encoding", "errors"]
---

# Decoding text is a separate failure from I/O

## Explanation

`OSError` is the base for operating-system failures: `FileNotFoundError`, `PermissionError`, `FileExistsError`, a path that is a directory. `UnicodeDecodeError` is a `ValueError`, not one of them, so `load_decision` catches `(OSError, UnicodeDecodeError)` and reports both as `io_error`; `\xff\xfe` read as UTF-8 raises it. The reverse trap: `except ValueError` also catches it, so `notes` keeps the bad `--session` check in its own `try`, or a corrupt transcript would be reported as a bad session id.

## Why it came up

Quiz on the non-UTF-8 test case and the dev's question about OSError; later, why `notes` uses two `try` blocks.
