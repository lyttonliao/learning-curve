# Reliability vs validity

## The concept

You have a model grader and a rubric, and the grader's scores look sensible. Before a prompt change or a model swap is decided by those scores, two separate things must hold: the grader gives the same grade again, and the grade is the right one. A check of one says nothing about the other, and the usual first check, rerunning the grader or adding a second one, answers only the first.

### What the two checks are

Both words come from measurement theory, and they apply to any instrument, a bathroom scale as much as a model grader.

- **Reliability** is how consistent a measurement is ([Validity (statistics) § Validity (accuracy)](https://en.wikipedia.org/wiki/Validity_(statistics)#Validity_(accuracy))). For graders it comes in two kinds: **inter-rater** reliability, whether different graders give the same grade to the same case, and **test-retest** (or intra-rater) reliability, whether one grader gives the same grade when it grades the case again ([Reliability (statistics) § Types](https://en.wikipedia.org/wiki/Reliability_(statistics)#Types)).
- **Validity** is "the degree to which it measures what it is supposed to measure" (same page, § Validity (accuracy)). For a grader, the usual evidence is **criterion validity**: compare its grades with a criterion already trusted to be right, such as expert labels ([§ Criterion validity](https://en.wikipedia.org/wiki/Validity_(statistics)#Criterion_validity)).

Checking a grader runs in four stages:

1. **Say what the grade should mean.** The thing you want measured, such as "the reply is factually correct", written down before any check. A rubric (see [Rubrics](rubrics.md)) is that statement for the grader.
2. **Check reliability.** Have a second grader, or the same one again, grade the same cases, and measure agreement (see [Inter-rater agreement](inter-rater-agreement.md)).
3. **Check validity.** Get reference labels from someone you trust, made without seeing the grader's output, and measure the grader's agreement with them.
4. **Decide.** Trust the grader for this kind of case only if both checks pass.

Two model judges grade eight replies as correct (1) or not (0); an expert labels the same replies blind. Agreement is measured with Cohen's kappa, where 1 is perfect agreement and 0 is what chance alone gives (taught in the next section):

```
expert  = [1, 1, 0, 1, 0, 0, 1, 0]
judge_1 = [1, 1, 1, 1, 0, 1, 1, 1]
judge_2 = [1, 1, 1, 1, 0, 1, 1, 1]
print("judge_1 vs judge_2", kappa(judge_1, judge_2))
print("judge_1 vs expert ", round(kappa(judge_1, expert), 3))
```

```
judge_1 vs judge_2 1.0
judge_1 vs expert  0.25
```

Stage 2 passes perfectly and stage 3 fails: both judges call three of the four wrong replies correct. Had you stopped at stage 2, you would have shipped a grader that is lenient on wrong answers, with a perfect agreement score as evidence.

**What a deterministic test does not tell you.** A unit test that always passes is perfectly reliable. If its expected value is wrong, it passes every run and is still wrong: rerunning it, like adding a second judge above, measures only stage 2. The same holds for a scale that always reads 500 grams heavy: very reliable, not valid ([Reliability (statistics) § Difference from validity](https://en.wikipedia.org/wiki/Reliability_(statistics)#Difference_from_validity)).

### Rules

**Reliability is necessary for validity, not sufficient.** "A test that is not reliable cannot possibly be valid" (same section): a grader that gives a case a 1 today and a 3 tomorrow cannot match the reference on both days. So a low agreement score is decisive, and you fix the rubric before checking anything else. A high one only permits stage 3.

**Graders that share a model and a prompt agree for shared reasons.** Two runs of one model, or two models from one family, read the same anchors the same way, so they are also wrong the same way, as `judge_1` and `judge_2` are. Zheng et al. found that few-shot examples raised GPT-4's consistency as a judge from 65.0% to 77.5%, and warn that "high consistency may not imply high accuracy" ([Judging LLM-as-a-Judge § 3.4 Addressing limitations](https://arxiv.org/html/2306.05685#S3.SS4)). Agreement between such graders is evidence of stage 2 only.

**The reference must be independent of the grader.** Label the reference before any grade exists, and do not show grades to the labeler. Ratings drift toward what the rater expects to see ([Inter-rater reliability § Disagreement](https://en.wikipedia.org/wiki/Inter-rater_reliability#Disagreement)), so a labeler who has seen the grader's answer moves toward it and inflates stage 3. If a reference label must change afterwards, record the change and report both scores.

**Validity holds for the cases you checked.** A grader validated on one topic is validated on that topic. Anthropic's eval guidance asks for test cases that "mirror your real-world task distribution", edge cases included ([Define success criteria and build evaluations § Eval design principles](https://platform.claude.com/docs/en/test-and-evaluate/define-success#eval-design-principles)). The reference set has to cover the kinds of cases, and the grade levels, the grader will meet in use.

## In this repo

The repo checks its model's rubric grades both ways: blind graders against each other for reliability, and against the developer's own blind ranking for validity. DESIGN.md states the limit of the first check in one line (`6c3f50b:DESIGN.md:L135`):

```
Agreement shows reliability only: graders share one model family and one set of anchors.
```

### Map

| Check | Stage | Where |
|---|---|---|
| Blind graders agree with each other | 2, reliability | `6c3f50b:evals/grader-runs/README.txt:L4-13`, runs 1-4 and 6 |
| Two extractions of one session agree with each other (drift) | 2, test-retest | [ADR 0066](../../decisions/0066-run-the-drift-check-as-two-blind-subagent-extractions.md) |
| Grades agree with the developer's order | 3, validity | `evals/golden-set.json`, `evals/holdout-601fbf50.json` |

### Traced flow: run 5, reliable and not valid

1. **Say what the grade should mean.** Importance, computed from three rubric grades, is exposure times what a gap would cost (`6c3f50b:DESIGN.md:L124`), and it picks which notes a reader is quizzed on (`6c3f50b:DESIGN.md:L116`).
2. **Check reliability.** Three blind graders (two Opus, one Sonnet) grade the notes of the golden and hold-out sessions (`6c3f50b:evals/grader-runs/README.txt:L11`). Every source gives "A negative test must assert why it failed" importance 8 ([ADR 0085](../../decisions/0085-grade-a-knowledge-level-per-note-the-user-s-chosen-level-rou.md)).
3. **Check validity.** The developer had ranked the hold-out's notes blind, from titles only (`6c3f50b:evals/holdout-601fbf50.json:L3`), and ranked that note last, as too obvious for a senior (`6c3f50b:evals/holdout-601fbf50.json:L4-6`). Against that order the grader median scores 59% pairwise; without the one note, 75% (`6c3f50b:evals/grader-runs/README.txt:L11`).
4. **Decide.** The grades measured what a gap would cost, not whether *this reader* has the gap. Decision: **grade a knowledge level per note** ([ADR 0085](../../decisions/0085-grade-a-knowledge-level-per-note-the-user-s-chosen-level-rou.md)). A new `level` grade says who already knows the concept; a note below the reader's configured level starts unchecked instead of being quizzed (`6c3f50b:DESIGN.md:L129`).

The validity check had to be built to be independent. Decision: **the blind hold-out rates extracted titles** ([ADR 0069](../../decisions/0069-the-blind-hold-out-rates-extracted-titles-not-a-raw-session.md)): a subagent extracts a session the rubric was never tuned on, and the developer rates titles and explanations with no grades shown. The cost the ADR names: the developer sees only what the extractor found, so the check cannot measure recall.

Notes: [Agreement measures accuracy; drift measures reliability](../../concepts/agreement-measures-accuracy-drift-measures-reliability.md), [A golden set turns hand labels into a score for the extractor](../../concepts/a-golden-set-turns-hand-labels-into-a-score-for-the-extracto.md), [Agreement on matched notes does not measure recall](../../concepts/agreement-on-matched-notes-does-not-measure-recall.md), [A 20-item eval cannot tell 70% from 80%](../../concepts/a-20-item-eval-cannot-tell-70-from-80.md)

## Footnotes

- The golden set first came from one session and was mostly Pydantic; it was replaced with notes from three sessions of different kinds ([ADR 0079](../../decisions/0079-replace-the-golden-set-with-notes-from-three-sessions-of-dif.md)). A validity set that covers one topic validates one topic.
- Drift counts levels between two runs on the same session, so it is a test-retest check; agreement with the golden set is the validity check. The rubric check required both, at least 75% agreement and at most 2 drifting notes ([ADR 0063](../../decisions/0063-check-the-rubric-against-the-golden-set-during-the-live-reru.md)).

## Sources

- [Validity (statistics) § Validity (accuracy)](https://en.wikipedia.org/wiki/Validity_(statistics)#Validity_(accuracy)), accessed 2026-12-27
- [Validity (statistics) § Criterion validity](https://en.wikipedia.org/wiki/Validity_(statistics)#Criterion_validity), accessed 2026-12-27
- [Reliability (statistics) § Types](https://en.wikipedia.org/wiki/Reliability_(statistics)#Types), accessed 2026-12-27
- [Reliability (statistics) § Difference from validity](https://en.wikipedia.org/wiki/Reliability_(statistics)#Difference_from_validity), accessed 2026-12-27
- [Zheng et al. 2023, Judging LLM-as-a-Judge § 3.4 Addressing limitations](https://arxiv.org/html/2306.05685#S3.SS4), accessed 2026-12-27
- [Inter-rater reliability § Disagreement](https://en.wikipedia.org/wiki/Inter-rater_reliability#Disagreement), accessed 2026-12-27
- [Define success criteria and build evaluations § Eval design principles](https://platform.claude.com/docs/en/test-and-evaluate/define-success#eval-design-principles), accessed 2026-12-27
