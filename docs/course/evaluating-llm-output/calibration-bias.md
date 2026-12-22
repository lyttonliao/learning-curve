# Calibration bias

## The concept

A grader can agree with others and still be off in one direction: every grade a little high, or a little low. That is a calibration bias, a systematic offset rather than noise. Exact-match agreement hides its direction; the **mean signed difference** shows it. A mean of -0.3 against a reference says the grader runs a third of a level low.

A second kind of bias flatters the evaluation itself. A score measured on the data the prompt was tuned on, or on items the prompt shows as examples, is optimistic: the grader can match by copying rather than judging. Anthropic's eval design principles ask for evals that "mirror your real-world task distribution" ([Define success criteria and build evaluations § Eval design principles](https://platform.claude.com/docs/en/test-and-evaluate/define-success#eval-design-principles)); a tuned-on set mirrors the prompt instead.

The defenses:

- Report the signed offset next to agreement.
- Hold out data the prompt never saw, and rate it blind.
- Remove prompt examples from the scored set.
- Write the pass bar down before scoring, so a near miss cannot be argued into a pass.

## In this repo

### Map

| Bias | Defense | Where |
|---|---|---|
| Graders offset from the developer | Mean signed difference | `c905ded:evals/grader-runs/README.txt:L13` |
| Tuned on the scored session | Blind hold-out `601fbf50` | [ADR 0069](../../decisions/0069-the-blind-hold-out-rates-extracted-titles-not-a-raw-session.md) |
| Prompt examples in the scored set | Score only the other notes | [ADR 0068](../../decisions/0068-score-the-golden-check-only-on-the-12-notes-not-used-as-skil.md) |
| Moving the bar after the result | Bar written first | [ADR 0063](../../decisions/0063-check-the-rubric-against-the-golden-set-during-the-live-reru.md) |

### Traced flow: the rubric check, `986bed3c`

1. Before the run, the bar is written down: keep the rubric if agreement with the golden set is at least 75% and drift at most 2, else tighten the prompt and rerun once ([ADR 0063](../../decisions/0063-check-the-rubric-against-the-golden-set-during-the-live-reru.md)).
2. Four golden notes appear as examples in the skill's rubric table. Scoring them would reward copying, so only the other 12 count ([ADR 0068](../../decisions/0068-score-the-golden-check-only-on-the-12-notes-not-used-as-skil.md)). The cost: a smaller denominator, a wider margin.
3. Two blind extractions run in separate subagents, so neither sees the other or the golden set ([ADR 0066](../../decisions/0066-run-the-drift-check-as-two-blind-subagent-extractions.md)).
4. The tightened rubric scores 71% on both, zero drift: one note short of the bar. Decision: **keep the rubric and record the miss** ([ADR 0067](../../decisions/0067-keep-the-tightened-yes-no-rubric-at-71-and-defer-a-separate.md)). The ADR names the bias: the score "is optimistic, since the fix was tuned on the session it was scored on".

Run 6 shows the offset measure in use (`c905ded:evals/grader-runs/README.txt:L13`): graders' `level` median against the developer's blind labels, 12 of 18 exact, 17 of 18 within one, mean -0.28. After the developer corrected one misread label, 13 of 18, 18 of 18, mean -0.17: the graders run slightly low.

## Footnotes

- The developer's correction was made after seeing the grades and is recorded as such in `corrections` in `evals/grader-runs/run6-dev.json`, so the rescored number is not blind.

## Sources

- [Define success criteria and build evaluations § Eval design principles](https://platform.claude.com/docs/en/test-and-evaluate/define-success#eval-design-principles), accessed 2026-12-18
