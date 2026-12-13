#### Importance grades (decided 2026-12-06)

The importance of a concept to a learner is not one property. Three questions describe the concept in this project; a fourth describes the person. They are graded apart and combined in code.

| Dimension | Question | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| `usage` | What share of the project's entry points run through it? | None: context only | One entry point | More than one, under half | Half or more |
| `gap_cost` | What does it cost to recover once the gap shows? | Nothing to fix | A local fix, found at once | A module reworked, or a bug that reaches users but can be undone | Redesign, migration or damage that cannot be undone |
| `leverage` | Which concepts build on it, and in how many areas? | None | One concept | Several concepts, one area | Two or more areas |

Example grades:

| Concept | `usage` | `gap_cost` | `leverage` |
|---|---|---|---|
| React reconciliation, in a React frontend | 3: every render, list and state update | 3: index-as-key leaves stale input state in reordered lists | 3: keys, `memo`, effect dependencies (UI and rendering); render profiling (performance) |
| B-trees, in a Postgres backend | 2: every indexed query, though the code never names it | 2: a composite index in the wrong column order gets a sequential scan | 3: column order, range scans, `LIKE 'x%'` vs `'%x'` (data and storage); reading `EXPLAIN` (performance) |

- **importance** = (`usage` + `leverage`) × `gap_cost`, exposure × severity: concept × project, stored on the note. **need** = importance × the learner's gap evidence (`signals`, and AI-written code nobody discussed, open question 21): what quiz priority ranks. A B-tree note matters little to a dev who already knows indexes.
- **Usage counts entry points** (decided 2026-12-06): commands a user, a hook or the skill can invoke, subcommands included; HTTP routes, jobs and pages in other projects. A share scales with project size, and a fixed unit stops graders counting one shared helper as one path or as three callers (hold-out note "`include_context=False`": 2 vs 3). This project has 8; `yaml_str` runs in 2, so `usage` 2. Upgrade: code lists the entry points per project instead of the extractor.
- **Gap cost reasons name the scenario first**, then the grade, so disagreement is visible as different scenarios (hold-out "stale schema": one grader saw `validate` reject the payload at once, 1; the other saw Claude misled until then, 2). Calibration comes from anchored examples per level. Where single grades disagree, grade three times and take the median (self-consistency); this cuts random variance at three times the cost, so it is for boundary notes, not every note.
- **Leverage counts areas, not items** (decided 2026-12-06): the extractor lists concepts that build on the note, including ones the project has not met, then counts areas from a fixed list (language, data and storage, APIs and networking, UI and rendering, concurrency, performance, testing, build and tooling, security, architecture). Free lists varied in granularity; fixed areas cannot be inflated by splitting items. The list stays as the reason, so it is auditable.
- **Gap cost is one scale**, recovery cost. Harm types are examples, not a second scale: style, readability, or a crash or hang seen on first run is usually 1; performance, maintainability, or a wrong result a test or rerun catches is usually 2; a model shape or architecture that cannot meet its requirements, silent wrong data, data loss or a security hole is usually 3. A correctness bug fixed in one line the first time it runs is 1, not 3. A design gap that never throws an error can still be 3.
- **Reach belongs to `part`** (§1), not importance.
- **Depth follows usage.** Grade, and explain, the concept at the shallowest depth that explains behaviour the project hits: the leftmost-prefix rule when the project has a composite index, not how B-tree pages split.
- **Reliability:** each grade is anchored by the table's columns, and a one-line `reason` is written before each grade. Anchors keep most of the agreement yes/no answers gave; the formula, exposure × severity with `usage` 0 filtered out, lives in code (open question 23).
- **Ranking across parts:** the dev ranks `project` notes first: they are what only this project can teach and what changing its code needs. Within a part, notes rank by importance.


This project's 8 entry points: transcript, validate, adr, notes, course init, course session-end (the SessionEnd hook), course queue, course done.
