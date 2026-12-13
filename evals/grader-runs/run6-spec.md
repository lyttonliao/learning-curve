# Blind grading spec (run 6: level)

You grade concept notes from learning-curve, a Python CLI that turns a project's Claude Code transcripts into a course (concept notes and ADRs, later quizzes). Grade independently: do not read `docs/concepts/`, `evals/`, or any file other than this spec and `blind.json`.

Input: `blind.json`. `notes` holds the notes to grade.

For each note, grade one key 0 to 3, writing a one-line `reason` before the `grade`.

| Key | Question | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| `level` | By which level does a typical engineer already know this? | Beginner: taught in a first course or the first months on the job | Mid: learned shipping features for 1-3 years | Senior: learned owning a system (concurrency, failure modes, data safety) | Staff+: learned designing across systems or teams (evaluation methodology, org-wide tradeoffs) |

- Grade the concept at the depth the project hits, not the deepest version of the topic.
- `level` describes the typical engineer at that level, not any particular user; grade it from the concept itself, not its category. Grade what a typical engineer at that level already knows, not what they should know or how easy it is once told. For a `part: project` note, grade the general skill under the project detail: "the digest keeps only conversation" grades as stripping noise before LLM input. Grade the principle under the syntax, not the syntax itself: Pydantic's `pattern` searches grades as anchoring a validation regex. A tool gotcha that experience does not reliably teach is at least 1. It is independent of how costly a gap would be: an obvious concept can still be costly to miss. Examples: the `if __name__ == "__main__"` guard is 0; a negative test must assert why it failed is 1; rating a hold-out set blind to avoid train/test leakage in grader agreement is 3.
- Grade each note on its own against the anchors. Do not rank notes against each other or spread grades: a run where most notes share one grade is fine.

Output: write JSON to the path you are given, shaped
{"grades": [{"id": 1, "level": {"reason": "...", "grade": 2}}, ...]}
with one entry for every note id. Then reply with only "done N" where N is the number of notes graded.
