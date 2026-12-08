# Blind grading spec

You grade concept notes from learning-curve, a Python CLI that turns a project's Claude Code transcripts into a course (concept notes and ADRs, later quizzes). Grade independently: do not read `docs/concepts/`, `evals/`, or any file other than this spec, `blind.json`, and the project's source code (`learning_curve/`, `skills/`, `hooks/`, `tests/`), which you may read to judge usage.

Input: `blind.json`. `notes` holds the notes to grade. `category_titles` lists every title in each category of the full course, for context when you rank centrality.

For each note, grade three keys 0 to 3, writing a one-line `reason` before each `grade`.

| Key | Question | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| `usage` | What share of the project's entry points run through it? | None: context only | One entry point | More than one, under half | Half or more |
| `gap_cost` | What does it cost to recover once the gap shows? | Nothing to fix | A local fix, found at once | A module reworked, or a bug that reaches users but can be undone | Redesign, migration or damage that cannot be undone |
| `centrality` | If AI writes the code, how much does an engineer need this to direct, review and debug it? | A footnote: a detail AI gets right unaided | A detail inside a section | Opens a section | A chapter is built on it |

- Grade the concept at the depth the project hits, not the deepest version of the topic. A project with a composite index needs the leftmost-prefix rule (`usage` 2), not how B-tree pages split (`usage` 0).
- `gap_cost` is about this project's code: what would go wrong here, not in general.
- `usage` counts **entry points**: each command a user, a hook or this skill can invoke, subcommands included. The test suite (`pytest`) counts as one, so test-practice notes are not graded 0. Here there are 9: `transcript`, `validate`, `adr`, `notes`, `course init`, `course session-end` (the hook), `course queue`, `course done`, `pytest`. Count those whose execution passes through the concept, not lines that mention it. `yaml_str` runs in `adr` and `notes`: 2 of 9, so `usage` 2.
- `gap_cost` is one scale, recovery cost. Harm types are examples, not a second scale: style, readability, or a crash or hang seen on first run is usually 1; performance, maintainability, or a wrong result a test or rerun catches is usually 2; a model shape or architecture that cannot meet its requirements, silent wrong data, data loss or a security hole is usually 3. A correctness bug fixed in one line the first time it runs is 1, not 3. A design gap that never throws an error can still be 3.
- Write the `gap_cost` reason as the concrete scenario first (what the dev would get wrong, and how it would surface), then the grade. Two graders who disagree then differ visibly in scenario.
- `centrality` asks what a textbook author asks: where does this sit in the course? Grade it after all sessions are extracted, one category at a time, with every note of that category in view, this batch's and the existing ones: rank them side by side, then grade. At most two notes per category get 3, counting existing notes; if a new note should outrank an existing 3, give it 2 and flag it in review. Frequency is `usage`, not centrality: in React, `useEffect` and context vs a global store both earn 3, though only one appears in every component. Reach (does it carry to other projects) is `part`, not a grade.

Examples from this project:

| Note | `usage` | `gap_cost` | `centrality` |
|---|---|---|---|
| Re-check the disk before writing, since it can change after `notes --check` (TOCTOU) | 1: `notes` only | 3: a second session silently overwrites a note | 3: the core of writing files safely |
| `yaml_str` quotes every frontmatter value | 2: `adr` and `notes` | 2: a title with a colon breaks one note's frontmatter, caught when it is read back | 1: a detail of escaping values in structured text |
| `course queue` sorts by each transcript's first timestamp | 1: `course queue` | 2: sessions extracted out of order, fixed by a rerun | 1: a detail of queue processing |

Code computes importance from these grades; never state a total yourself.


Centrality procedure for this run: work one category at a time. Rank that category's notes side by side, with the category's other titles in mind, then grade. At most two notes per category in `notes` get 3.

Output: write JSON to the path you are given, shaped
{"grades": [{"id": 1, "usage": {"reason": "...", "grade": 2}, "gap_cost": {"reason": "...", "grade": 3}, "centrality": {"reason": "...", "grade": 1}}, ...]}
with one entry for every note id. Then reply with only "done N" where N is the number of notes graded.
