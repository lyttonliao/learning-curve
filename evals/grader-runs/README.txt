Blind grader runs on the 21 hold-out notes of session 601fbf50 (ids match holdout-blind.json).
Line format: id part usage gap_cost leverage.
run1: harm-type gap_cost anchors. run2: recovery-cost anchors. run3: entry points, scenario-first gap reasons, fixed leverage areas (spec in run3-spec.md).
See DESIGN.md section 10, step 7, for the agreement numbers.

run5 (2026-12-08): three blind graders (a, b: Opus; c: Sonnet) graded usage, gap_cost and centrality for the 51 live notes of the golden and hold-out sessions, plus 4 golden notes whose live match came from another session. Files: run5-spec.md (prompt), run5-blind.json (input), run5-a/b/c.json (grades with reasons), run5-key.json (id to concept slug). Scored against the dev's orders in ../golden-set.json and ../holdout-601fbf50.json; numbers in DESIGN.md section 10, step 7.
