---
title: "argparse: optional positional and `store_true` flag"
kind: "concept"
category: "Building CLIs"
part: "tools"
importance: 3
rubric: {"usage": {"reason": "Every CLI module parses arguments with argparse: 8 of 9.", "grade": 3}, "gap_cost": {"reason": "Dev writes `action=\"Store_true\"` or forgets `nargs`; argparse fails on the first run, fixed in one line.", "grade": 1}, "centrality": {"reason": "argparse syntax AI writes correctly.", "grade": 0}, "level": {"reason": "argparse positional, nargs and store_true are basic CLI building.", "grade": 0}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L131-135"}]
tags: ["argparse", "cli"]
---

# argparse: optional positional and `store_true` flag

## Explanation

A name without dashes is a positional argument, required by default; `nargs="?"` makes it zero or one, defaulting to `None`. A `--name` is an optional flag; `action="store_true"` takes no value and is `True` only when passed. `parse_args` returns a `Namespace`; an unknown flag prints usage to stderr and exits 2.

## Why it came up

Line-by-line walkthrough of `validate.py`.
