# Inter-rater agreement

## The concept

Inter-rater agreement measures how far two or more raters give the same grade to the same items. The simplest measure is **percent agreement**: the share of items where the raters match ([McHugh 2012 § Percent agreement](https://pmc.ncbi.nlm.nih.gov/articles/PMC3900052/#sec4)).

Percent agreement ignores chance. Two raters guessing at random on a 0-3 scale still match about a quarter of the time, more if both favor one grade. **Cohen's kappa** corrects for this: it ranges from -1 to +1, "where 0 represents the amount of agreement that can be expected from random chance, and 1 represents perfect agreement" ([§ Cohen's kappa](https://pmc.ncbi.nlm.nih.gov/articles/PMC3900052/#sec5)). Cohen's bands call 0.61-0.80 "substantial", which McHugh warns is generous: read as percent agreement, 61% would mean almost 40% of the data is faulty. (Kappa and percent agreement are different scales; the warning is about how loose the bands are.)

For ordered grades, exact match is strict. Two more views help:

- **Within one**: grades that differ by at most one level. A 2 against a 3 is a near miss; a 0 against a 3 is a real split.
- **Pairwise order**: for each pair of items, do both raters rank them the same way? It ignores a rater who grades everything one level high and keeps whether they agree on what matters more.

Model judges have their own known disagreements with humans: favoring the first answer shown (position bias), favoring longer answers (verbosity bias), and favoring their own outputs (self-enhancement bias) ([Zheng et al. 2023 § 3.3 Limitations of LLM-as-a-Judge](https://arxiv.org/html/2306.05685#S3.SS3)).

## In this repo

### Map

| Run | Raters | Measures | Where |
|---|---|---|---|
| 1-3 | Blind graders vs each other, 21 hold-out notes | Exact match per dimension, pairwise order | `c905ded:evals/grader-runs/README.txt:L4-7` |
| 4 | Opus, Sonnet, the extractor | Exact, within one, pairwise | `c905ded:evals/grader-runs/README.txt:L9` |
| 6 | Three graders vs each other and the developer | Exact, within one, mean offset | `c905ded:evals/grader-runs/README.txt:L13` |

### Traced flow: run 4, centrality

1. Opus and Sonnet grade `centrality` for 55 notes, blind, per category (`c905ded:evals/grader-runs/README.txt:L9`).
2. Opus vs Sonnet: 45 of 55 exact, all 55 within one, 99% pairwise. The extractor, which was not blind, against Opus: 40 of 55 and 94%; against Sonnet: 32 of 55 and 90%.
3. Three grades per note, and they split. Decision: **resolve by the median of three** ([ADR 0084](../../decisions/0084-resolve-grader-splits-by-the-median-of-three-with-equal-weig.md)). Weighting the main session or the stronger model was rejected; every grader counts equally. 15 notes changed.

Exact match on a 0-3 scale was the hard number; pairwise order stayed between 76% and 99% (`c905ded:evals/grader-runs/README.txt:L4-13`). The graders agreed on ranking more than on levels. Levels still matter: `importance` is computed from the 0-3 grades.

## Footnotes

- The repo reports percent agreement, not kappa. DESIGN plans a kappa of at least 0.6 on hand-graded answers before trusting a strict quiz gate (`c905ded:DESIGN.md:L179`).

## Sources

- [McHugh 2012 § Percent agreement](https://pmc.ncbi.nlm.nih.gov/articles/PMC3900052/#sec4), accessed 2026-12-18
- [McHugh 2012 § Cohen's kappa](https://pmc.ncbi.nlm.nih.gov/articles/PMC3900052/#sec5), accessed 2026-12-18
- [Zheng et al. 2023, Judging LLM-as-a-Judge § 3.3 Limitations of LLM-as-a-Judge](https://arxiv.org/html/2306.05685#S3.SS3), accessed 2026-12-18
