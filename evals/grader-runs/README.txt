Blind grader runs on the 21 hold-out notes of session 601fbf50 (ids match holdout-blind.json).
Line format: id part usage gap_cost leverage.
run1: harm-type gap_cost anchors. run2: recovery-cost anchors. run3: entry points, scenario-first gap reasons, fixed leverage areas (spec in run3-spec.md).
See DESIGN.md section 10, step 7, for the agreement numbers.

run5 (2026-12-08): three blind graders (a, b: Opus; c: Sonnet) graded usage, gap_cost and centrality for the 51 live notes of the golden and hold-out sessions, plus 4 golden notes whose live match came from another session. Files: run5-spec.md (prompt), run5-blind.json (input), run5-a/b/c.json (grades with reasons), run5-key.json (id to concept slug). Scored against the dev's orders in ../golden-set.json and ../holdout-601fbf50.json; numbers in DESIGN.md section 10, step 7.

run6 (2026-12-09): three blind graders (a, b: Opus; c: Sonnet) graded `level` for all 143 notes under run6-spec.md (final wording, SKILL.md 2049eda). Files: run6-spec.md, run6-blind.json, run6-key.json, run6-a/b/c.json, run6-dev.json (dev's blind labels on 20 notes, taken before any grades). The median was backfilled into each note's rubric. Pairwise exact agreement 80-89%, no note spread 2+. Median vs dev (18 scored; 24, 100, 131 excluded as spec examples): 12/18 exact, 17/18 within one, mean -0.28.
