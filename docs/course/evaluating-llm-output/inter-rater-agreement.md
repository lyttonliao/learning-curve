# Inter-rater agreement

## The concept

To check a grader's reliability you have two graders grade the same cases and count how often they match. That count flatters them. On a pass/fail scale two graders who never read the cases still match about half the time, and if both pass most cases, they match most of the time. You need a number that starts at "no better than chance".

### What chance-corrected agreement is

**Percent agreement** (also called the joint probability of agreement) is the share of cases where two raters give the same grade. It is the simplest measure, and it "does not take into account the fact that agreement may happen solely based on chance"; the fewer the categories, the more chance agreement there is ([Inter-rater reliability § Joint probability of agreement](https://en.wikipedia.org/wiki/Inter-rater_reliability#Joint_probability_of_agreement)).

**Cohen's kappa** (κ) corrects for it. scikit-learn defines it as κ = (p_o − p_e) / (1 − p_e), where p_o is the observed agreement and p_e "the expected agreement when both annotators assign labels randomly", estimated from each annotator's own label frequencies ([sklearn.metrics.cohen_kappa_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html#sklearn.metrics.cohen_kappa_score)). It runs from −1 to 1: 1 is complete agreement, 0 "no agreement beyond what would be expected by chance". It is computed in four stages:

1. **Collect.** Two raters grade the same N cases independently, each into the same set of categories.
2. **Observe.** p_o is the share of cases where the two grades match.
3. **Expect.** For each category, multiply the share of cases rater A put there by the share rater B put there; p_e is the sum. That is how often they would match if each kept their own habits but assigned grades at random ([Cohen's kappa § Definition](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Definition)).
4. **Correct.** κ is the part of the possible agreement above chance, (p_o − p_e), as a share of all the room above chance, (1 − p_e).

Two graders mark ten replies pass (P) or fail (F), computed by hand and checked against scikit-learn:

```
def kappa(a, b):
    n = len(a)
    p_o = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    p_e = sum(ca[k] * cb[k] for k in ca) / n**2
    return p_o, p_e, (p_o - p_e) / (1 - p_e)

a = list("PPPPPFPFFF")
b = list("PPPPPFFPFF")
print([round(x, 3) for x in kappa(a, b)], round(cohen_kappa_score(a, b), 3))
```

```
[0.8, 0.52, 0.583] 0.583
```

They match on 8 of 10 (p_o = 0.8). Each passes 6 of 10, so chance alone gives 0.6 × 0.6 + 0.4 × 0.4 = 0.52. κ = (0.8 − 0.52) / (1 − 0.52) = 0.583. Now replace grader B with one that passes everything, `b = list("PPPPPPPPPP")`, against an `a` that passes 8:

```
[0.8, 0.8, 0.0] 0.0
```

Still 80% agreement, and κ = 0: a grader that ignores the case matches exactly as often as chance predicts.

**What accuracy does not do.** Accuracy compares a prediction with ground truth and has no chance term. scikit-learn's user guide says kappa "is intended to compare labelings by different human annotators, not a classifier versus a ground truth" ([Metrics and scoring § Cohen's kappa](https://scikit-learn.org/stable/modules/model_evaluation.html#cohen-s-kappa)). Use kappa where neither rater is the truth; when one side is the reference, you are checking validity (see [Reliability vs validity](reliability-vs-validity.md)).

### Rules

**Chance comes from the raters' own label frequencies, so a skewed label mix lowers kappa.** Keep 80% agreement but make both graders pass 8 of 10 (`a = "PPPPPPPPFF"`, `b = "PPPPPPPFPF"`): p_e rises to 0.8 × 0.8 + 0.2 × 0.2 = 0.68, and κ falls to 0.375. Kappas are higher when categories are about equally common, and tend to understate agreement on a rare one ([Cohen's kappa § Interpreting magnitude](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Interpreting_magnitude), [§ Limitations](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Limitations)). Report label counts next to κ.

**On an ordered scale, weight the misses by distance.** Plain kappa counts a 2 against a 3 as the same miss as a 0 against a 3. Weighted kappa scores each disagreement by how far apart the grades are, linearly (|i − j|) or quadratically ([Cohen's kappa § Weighted kappa](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Weighted_kappa)); scikit-learn takes `weights="linear"` or `"quadratic"`. Two graders against the same 0-3 reference, each matching 4 of 8 exactly, one always within a level, one off by two or three:

```
ref  = [0, 1, 1, 2, 2, 3, 3, 1]
near = [1, 1, 2, 2, 3, 3, 2, 1]
far  = [3, 1, 0, 2, 0, 3, 0, 1]
for name, g in [("near", near), ("far", far)]:
    print(name, round(cohen_kappa_score(ref, g), 3), round(cohen_kappa_score(ref, g, weights="linear"), 3))
```

```
near 0.289 0.5
far 0.347 0.122
```

Unweighted kappa ranks the far grader higher. Weighted kappa ranks them the way a reader would.

**Cohen's kappa is for exactly two raters.** scikit-learn computes it for two annotators only, and for binary or multiclass labels, not multilabel (user guide, same section). For three or more graders, report each pair, or use Fleiss' kappa, the measure for more than two raters ([Cohen's kappa § Fleiss' kappa](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Fleiss'_kappa)).

**Bands for kappa are conventions, not evidence.** Landis and Koch's bands call 0.61-0.80 "substantial", and they "supplied no evidence to support it"; Fleiss's bands differ ([Cohen's kappa § Interpreting magnitude](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Interpreting_magnitude)). In a simulation the same page cites, raters 85% accurate got κ 0.49 with two categories and 0.69 with ten. Fix a threshold for your own use before you measure, and compare kappas only across the same scale. Then test the threshold against the interval, not the point: κ from a small set is a wide range, and the page names the bootstrap as one way to get its standard error ([Cohen's kappa § Hypothesis testing and confidence interval](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Hypothesis_testing_and_confidence_interval)). Two graders agreeing on 24 of 30 balanced pass/fail cases give κ 0.6; resampling the 30 cases 10,000 times puts 95% of the κ values between 0.28 and 0.86. The same agreement on 120 cases narrows it to 0.45-0.73. Gate on the interval's lower bound, or size the set until that bound can clear the threshold.

**Agreement on order is a separate question.** One definition of reliable raters is that they agree on which case is better and which is worse, not on the exact grade ([Inter-rater reliability § Concept](https://en.wikipedia.org/wiki/Inter-rater_reliability#Concept)). If grades are only used to rank cases, measure that: for every pair of cases both raters grade differently, check that both put the same one higher (see [Calibration bias](calibration-bias.md) for a grader whose grades all miss and whose order is perfect).

## In this repo

The repo measures agreement between blind model graders on its 0-3 rubric grades, run by run, and reports percent agreement: exact match, within one level, and pairwise order. DESIGN plans the harder bar for later: Cohen's kappa of at least about 0.6 on about 30 hand-graded quiz answers before a strict quiz gate is trusted (`6c3f50b:DESIGN.md:L179`). On 30 cases a measured 0.6 spans roughly 0.3 to 0.85, so that gate needs either more cases or a bar on the lower bound.

### Map

| Run | Raters | Measures | Where |
|---|---|---|---|
| 1-3 | Opus and Sonnet, blind, 21 hold-out notes | Exact match per dimension, pairwise order | `6c3f50b:evals/grader-runs/README.txt:L4-7` |
| 4 | Opus, Sonnet, the extractor | Exact, within one, pairwise | `6c3f50b:evals/grader-runs/README.txt:L9` |
| 6 | Three blind graders on `level`, 143 notes; their median against the developer | Exact, within one, mean offset | `6c3f50b:evals/grader-runs/README.txt:L13` |

### Traced flow: run 4, centrality

1. **Collect.** Opus and Sonnet grade `centrality` for 55 notes, blind, per category; the extractor, which was not blind, graded them too (`6c3f50b:evals/grader-runs/README.txt:L9`).
2. **Observe.** Opus vs Sonnet: 45 of 55 exact, all 55 within one, 99% pairwise. The extractor against Opus: 40 of 55 and 94%; against Sonnet: 32 of 55 and 90%.
3. **Resolve the split.** Three grades per note, and they split. Decision: **resolve by the median of three** ([ADR 0084](../../decisions/0084-resolve-grader-splits-by-the-median-of-three-with-equal-weig.md)). Weighting the main session or the stronger model was rejected; no grader earns more weight until one is scored against the developer's own labels. 15 notes changed.

Pairwise order stayed between 76% and 99% across runs 1-4 while exact match per dimension went as low as 9 of 21 (`6c3f50b:evals/grader-runs/README.txt:L4-9`): the graders agreed on ranking more than on levels. Levels still matter, because `importance` is computed from the 0-3 grades.

### Kappa on run 6, computed

The run 6 files are kept, so kappa can be computed from them. Each grader file holds one `level` grade per note, `evals/grader-runs/run6-a.json`, `-b.json` and `-c.json`; scikit-learn's `cohen_kappa_score` over the 143 notes gives:

| Pair | Exact | κ | Linear-weighted κ |
|---|---|---|---|
| a vs b (Opus, Opus) | 127/143 | 0.804 | 0.850 |
| a vs c (Opus, Sonnet) | 115/143 | 0.659 | 0.746 |
| b vs c (Opus, Sonnet) | 121/143 | 0.734 | 0.801 |

The grades are skewed, 86-88 of 143 at level 1 for each grader, which is why 80-89% exact agreement comes out as κ 0.66-0.80. The two Opus runs agree most, as a shared model would. Against the developer's 18 scored labels (`evals/grader-runs/run6-dev.json`), the grader median reaches 13 of 18 exact but κ 0.461 (0.536 linear-weighted): the developer used level 1 for 11 of 18, so chance agreement is high. Eighteen cases is too few to rank that against the grader pairs. One more match would give 0.553 and one more miss 0.372. A bootstrap (resample the 18 cases with replacement 10,000 times and recompute κ each time) puts 95% of the values between 0.08 and 0.79. The grader pairs rest on 143 cases each.

Notes: [Cohen's kappa corrects agreement for chance](../../concepts/cohen-s-kappa-corrects-agreement-for-chance.md), [Pairwise order agreement compares two rankings and skips ties](../../concepts/pairwise-order-agreement-compares-two-rankings-and-skips-tie.md), [Use the median, not the mean, to combine ordinal grades](../../concepts/use-the-median-not-the-mean-to-combine-ordinal-grades.md), [Graded one at a time, an LLM clusters; grade a category side by side](../../concepts/graded-one-at-a-time-an-llm-clusters-grade-a-category-side-b.md)

## Sources

- [Inter-rater reliability § Joint probability of agreement](https://en.wikipedia.org/wiki/Inter-rater_reliability#Joint_probability_of_agreement), accessed 2026-12-27
- [Inter-rater reliability § Concept](https://en.wikipedia.org/wiki/Inter-rater_reliability#Concept), accessed 2026-12-27
- [sklearn.metrics.cohen_kappa_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html#sklearn.metrics.cohen_kappa_score), accessed 2026-12-27
- [Metrics and scoring § Cohen's kappa](https://scikit-learn.org/stable/modules/model_evaluation.html#cohen-s-kappa), accessed 2026-12-27
- [Cohen's kappa § Definition](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Definition), accessed 2026-12-27
- [Cohen's kappa § Hypothesis testing and confidence interval](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Hypothesis_testing_and_confidence_interval), accessed 2026-12-29
- [Cohen's kappa § Interpreting magnitude](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Interpreting_magnitude), accessed 2026-12-27
- [Cohen's kappa § Limitations](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Limitations), accessed 2026-12-27
- [Cohen's kappa § Weighted kappa](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Weighted_kappa), accessed 2026-12-27
- [Cohen's kappa § Fleiss' kappa](https://en.wikipedia.org/wiki/Cohen%27s_kappa#Fleiss'_kappa), accessed 2026-12-27
