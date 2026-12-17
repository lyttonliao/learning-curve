Blind grader runs on the 21 hold-out notes of session 601fbf50 (ids match holdout-blind.json).
Line format: id part usage gap_cost leverage.
run1: harm-type gap_cost anchors. run2: recovery-cost anchors. run3: entry points, scenario-first gap reasons, fixed leverage areas (spec in run3-spec.md).
Agreement on the 21 notes (part / usage / gap_cost / leverage exact matches, then pairwise order):
  run1  harm-type anchors                              18 15 11 15  81%
  run2  recovery-cost anchors                          20 10 19  9  76%
  run3  entry points, scenario-first reasons, areas    19 19 15 18  89%

run4 (2026-12-07, no files kept): Opus and Sonnet graded batch 1's centrality blind, per category, against the extractor. Opus vs Sonnet exact 45/55, within one 55/55, pairwise 99%; extractor vs Opus 40/55 and 94%, vs Sonnet 32/55 and 90%. Final grade = median of the three; 15 notes changed.

run5 (2026-12-08): three blind graders (a, b: Opus; c: Sonnet) graded usage, gap_cost and centrality for the 51 live notes of the golden and hold-out sessions, plus 4 golden notes whose live match came from another session. Files: run5-spec.md (prompt), run5-blind.json (input), run5-a/b/c.json (grades with reasons), run5-key.json (id to concept slug). Scored against the dev's orders in ../golden-set.json and ../holdout-601fbf50.json; golden set (14 matched notes): grader median 90%, extractor 75% pairwise. Hold-out (11 notes, dev blind): extractor 68%, median 59%; 88% and 75% without the one note the dev ranked last as below the knowledge bar.

run6 (2026-12-09): three blind graders (a, b: Opus; c: Sonnet) graded `level` for all 143 notes under run6-spec.md (final wording, SKILL.md 2049eda). Files: run6-spec.md, run6-blind.json, run6-key.json, run6-a/b/c.json, run6-dev.json (dev's blind labels on 20 notes, taken before any grades). The median was backfilled into each note's rubric. Pairwise exact agreement 80-89%, no note spread 2+. Median vs dev (18 scored; 24, 100, 131 excluded as spec examples): 12/18 exact, 17/18 within one, mean -0.28. Correction (2026-12-09, after seeing grades): dev label 81 changed 2 -> 0, the dev had misread it as general idempotency; see `corrections` in run6-dev.json. Rescored: 13/18 exact, 18/18 within one, mean -0.17. Notes unchanged: the backfill uses the grader median.
