---
title: "Decoding text is a separate failure from I/O"
kind: "debug"
category: "Building CLIs"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`validate`, `adr`, `notes` and `transcript` read input files as text: 4 of 9.", "grade": 2}, "gap_cost": {"reason": "Binary input escapes `except OSError` and prints a traceback; seen on the first such input, fixed in one line.", "grade": 1}, "centrality": {"reason": "A detail inside error handling for file input.", "grade": 1}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6", "f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L135"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L158"}, {"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L122-135"}, {"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L801"}]
tags: ["encoding", "errors"]
---

# Decoding text is a separate failure from I/O

## Explanation

`OSError` is the base for operating-system failures: `FileNotFoundError`, `PermissionError`, `FileExistsError`, a path that is a directory. `UnicodeDecodeError` is a `ValueError`, not one of them, so `load_decision` catches `(OSError, UnicodeDecodeError)` and reports both as `io_error`; `\xff\xfe` read as UTF-8 raises it.

## Why it came up

Quiz on the non-UTF-8 test case and the dev's question about OSError.
