# Calibration bias

## The concept

A grader can pass a reliability check and still be wrong the same way every time: a little harsh, fond of long answers, partial to whichever answer comes first. An evaluation can be wrong the same way too, when it is scored on the very cases the prompt was tuned on. Errors that point one way do not cancel out over more cases, so a bigger test set does not fix them.

### What bias is

**Bias** is systematic error: a deviation in the same direction on every case, or on every case of one kind. **Noise** is random error: deviations in both directions that average out. A scale that always reads 500 grams heavy is biased and perfectly consistent ([Reliability (statistics) § Difference from validity](https://en.wikipedia.org/wiki/Reliability_(statistics)#Difference_from_validity)); a grader that runs one level low is the same instrument. **Calibration** is how closely a grader's levels line up with the reference's levels; a calibration bias is an offset between them.

Bias can enter at each stage of an evaluation:

1. **Choose cases.** The test set leans if it does not look like real use, or if the prompt has already seen it.
2. **Grade.** The grader leans: an offset on the scale, or a preference for some feature unrelated to quality, such as position or length.
3. **Compare.** The comparison leans if the reference labels or the pass bar move after the grades are seen.
4. **Report.** A single agreement number hides the direction of the error, so the report must show it.

Two graders against the same 0-3 reference on six cases. One runs a level low on every case; the other misses both ways. For each, the count of exact and within-one matches, the **mean signed difference** (grader minus reference, averaged, so misses in opposite directions cancel and an offset remains), and the share of case pairs both put in the same order:

```
ref    = [1, 1, 2, 2, 3, 3]
biased = [0, 0, 1, 1, 2, 2]   # one level low on every item
noisy  = [2, 1, 1, 3, 3, 2]   # off both ways
```

```
biased [0, 0, 1, 1, 2, 2] {'exact': 0, 'within_one': 6, 'mean_signed': -1.0, 'order': '12/12'}
noisy  [2, 1, 1, 3, 3, 2] {'exact': 2, 'within_one': 6, 'mean_signed': 0.0, 'order': '7/9'}
```

Order counts only pairs that both the reference and the grader grade differently. The biased grader matches no case exactly, yet the mean signed difference names its whole error, −1.0, and it orders every pair correctly. The noisy grader matches two cases exactly and has a mean of 0.0, so by exact match and by mean it looks better. Its errors show up only in the order column, where it swaps 2 of 9 pairs.

**What exact-match accuracy does not do.** Accuracy counts how often a grader misses, not which way. By exact match the biased grader is the worse one (0 of 6 against 2 of 6). Yet its whole error is one known number, and for ranking it is already perfect; the noisy grader's errors have no single fix.

### Rules

**Report the signed offset next to agreement.** Exact match and kappa both treat a miss high and a miss low alike. The mean signed difference shows a direction: −0.3 says the grader runs about a third of a level low against the reference. A large offset with high order agreement points to the anchors, which the grader reads one level apart from the reference; a mean near 0 with low order agreement points to noise in individual cases.

**A model judge leans toward position, length and itself; control each.** Zheng et al. found strong **position bias** in the judges they tested: asked which of two answers is better, most favor the first one shown. They also found **verbosity bias**, a preference for a longer answer even when it adds nothing, and **self-enhancement bias**, a preference for answers the judge model wrote itself, though their data could not settle that one ([Judging LLM-as-a-Judge § 3.3 Limitations of LLM-as-a-Judge](https://arxiv.org/html/2306.05685#S3.SS3)). Their conservative fix for position bias is to judge each pair twice in swapped order and count a win only when both orders agree, otherwise a tie ([§ 3.4 Addressing limitations](https://arxiv.org/html/2306.05685#S3.SS4)):

```
def verdict(first_order, swapped_order):
    return first_order if first_order == swapped_order else "tie"

print(verdict("A", "A"))   # A wins as first and as second
print(verdict("A", "B"))   # the judge picked whichever answer came first
```

```
A
tie
```

**Score on cases the prompt was never tuned on.** A prompt revised until it gets a set of cases right will score well on that set whether or not it generalizes, and a case shown in the prompt as an example can be matched by copying. Anthropic's guide states its targets on a "held-out test set" ([Define success criteria and build evaluations § Define your success criteria](https://platform.claude.com/docs/en/test-and-evaluate/define-success#define-your-success-criteria)) and asks for evals that "mirror your real-world task distribution" ([§ Eval design principles](https://platform.claude.com/docs/en/test-and-evaluate/define-success#eval-design-principles)). Keep the tuning cases and prompt examples out of the scored set, or report their score separately.

**Fix the reference and the pass bar before you see the grades.** Ratings drift toward what the rater expects ([Inter-rater reliability § Disagreement](https://en.wikipedia.org/wiki/Inter-rater_reliability#Disagreement)), and a person labeling the reference after seeing the grades expects the grades. A pass bar chosen after the score is known has the same problem: a near miss gets argued into a pass. Write both down first. If a label turns out to be a misreading, correct it, and record the correction and both scores.

## In this repo

The repo checks its graders for offset as well as agreement, and guards each stage with a decision: a blind hold-out for the cases, blind graders, a pass bar written before the run, and a logged correction when a reference label changed. The general rule is the line in DESIGN.md that agreement shows reliability only (`6c3f50b:DESIGN.md:L135`).

### Map

| Stage | Bias | Defense | Where |
|---|---|---|---|
| Choose cases | Tuned on the scored session | Blind hold-out `601fbf50` | [ADR 0069](../../decisions/0069-the-blind-hold-out-rates-extracted-titles-not-a-raw-session.md) |
| Choose cases | Prompt examples in the scored set | Score only the other notes | [ADR 0068](../../decisions/0068-score-the-golden-check-only-on-the-12-notes-not-used-as-skil.md) |
| Grade | Graders seeing each other or the answer key | Blind subagents, numbered notes | [ADR 0066](../../decisions/0066-run-the-drift-check-as-two-blind-subagent-extractions.md), `6c3f50b:evals/grader-runs/run6-spec.md:L3` |
| Compare | Moving the bar after the result | Bar written first | [ADR 0063](../../decisions/0063-check-the-rubric-against-the-golden-set-during-the-live-reru.md) |
| Compare | Reference labels edited after seeing grades | Labels taken blind; corrections logged | `6c3f50b:evals/grader-runs/run6-dev.json:L2`, `6c3f50b:evals/grader-runs/run6-dev.json:L30-38` |
| Report | Graders offset from the developer | Mean signed difference | `6c3f50b:evals/grader-runs/README.txt:L13` |

### Traced flow: the rubric check on session `986bed3c`

1. **Compare (the bar, set first).** Before the run, the bar is written down: keep the rubric if agreement with the golden set is at least 75% and drift at most 2, else tighten the prompt and rerun once ([ADR 0063](../../decisions/0063-check-the-rubric-against-the-golden-set-during-the-live-reru.md)). The ADR's reason: writing the threshold down first stops a borderline result being argued into a pass.
2. **Choose cases.** Four golden notes appear as examples in the skill's rubric table. Scoring them would reward copying, so only the other 12 count ([ADR 0068](../../decisions/0068-score-the-golden-check-only-on-the-12-notes-not-used-as-skil.md)). The cost: a smaller denominator, a wider margin.
3. **Grade.** Two blind extractions run in separate subagents, so neither sees the other or the golden set ([ADR 0066](../../decisions/0066-run-the-drift-check-as-two-blind-subagent-extractions.md)).
4. **Report.** The tightened rubric scores 71% on both, zero drift: one note short of the bar. Decision: **keep the rubric and record the miss** ([ADR 0067](../../decisions/0067-keep-the-tightened-yes-no-rubric-at-71-and-defer-a-separate.md)). The ADR names the remaining bias: the score "is optimistic, since the fix was tuned on the session it was scored on". That is the gap the blind hold-out closes ([ADR 0069](../../decisions/0069-the-blind-hold-out-rates-extracted-titles-not-a-raw-session.md)).

Run 6 shows the offset measure in use (`6c3f50b:evals/grader-runs/README.txt:L13`): the graders' median `level` against the developer's blind labels, 12 of 18 exact, 17 of 18 within one, mean −0.28. The developer then corrected one misread label, after seeing the grades, and logged it: note 81 from 2 to 0, with the graders at 0, 0, 0 (`6c3f50b:evals/grader-runs/run6-dev.json:L30-38`). Rescored: 13 of 18, 18 of 18, mean −0.17. The graders run slightly low, and both scores are reported.

Notes: [A constant offset keeps a grader's order; random disagreement reorders](../../concepts/a-constant-offset-keeps-a-grader-s-order-random-disagreement.md), [A blind grader gets numbered notes, never the answer key](../../concepts/a-blind-grader-gets-numbered-notes-never-the-answer-key.md), [Score a prompt on a held-out set it was never tuned on](../../concepts/score-a-prompt-on-a-held-out-set-it-was-never-tuned-on.md), [Set the pass threshold before the run](../../concepts/set-the-pass-threshold-before-the-run.md), [Take reference labels blind, and log any change made after seeing grades](../../concepts/take-reference-labels-blind-and-log-any-change-made-after-se.md)

## Footnotes

- Because the correction was made after seeing the grades, the rescored number is not blind; the README reports it next to the original rather than in its place (`6c3f50b:evals/grader-runs/README.txt:L13`).
- Three of the 20 developer labels are excluded from scoring because those notes are examples in the grading spec (`6c3f50b:evals/grader-runs/run6-dev.json:L3-7`), the same leak [ADR 0068](../../decisions/0068-score-the-golden-check-only-on-the-12-notes-not-used-as-skil.md) closed for the golden set.

## Sources

- [Reliability (statistics) § Difference from validity](https://en.wikipedia.org/wiki/Reliability_(statistics)#Difference_from_validity), accessed 2026-12-27
- [Zheng et al. 2023, Judging LLM-as-a-Judge § 3.3 Limitations of LLM-as-a-Judge](https://arxiv.org/html/2306.05685#S3.SS3), accessed 2026-12-27
- [Zheng et al. 2023, Judging LLM-as-a-Judge § 3.4 Addressing limitations](https://arxiv.org/html/2306.05685#S3.SS4), accessed 2026-12-27
- [Define success criteria and build evaluations § Define your success criteria](https://platform.claude.com/docs/en/test-and-evaluate/define-success#define-your-success-criteria), accessed 2026-12-27
- [Define success criteria and build evaluations § Eval design principles](https://platform.claude.com/docs/en/test-and-evaluate/define-success#eval-design-principles), accessed 2026-12-27
- [Inter-rater reliability § Disagreement](https://en.wikipedia.org/wiki/Inter-rater_reliability#Disagreement), accessed 2026-12-27
