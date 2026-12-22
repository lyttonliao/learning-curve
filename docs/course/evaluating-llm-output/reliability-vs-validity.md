# Reliability vs validity

## The concept

Two different questions about a measurement:

- **Reliability**: does it give the same answer again, from another rater or the same rater later? McHugh separates **interrater** reliability, across raters, from **intrarater** reliability, one rater over repeated looks at the same case, and notes that even one person does not reliably record the same value twice ([McHugh 2012 § Theoretical issues in measurement of rater reliability](https://pmc.ncbi.nlm.nih.gov/articles/PMC3900052/#sec2)).
- **Validity**: does it measure what it claims to? "Research data are meaningful only when data collectors record data that accurately represent the state of the variables under observation" (same section).

Reliability is necessary for validity, not sufficient. Graders who share a blind spot agree perfectly and are wrong together.

That is the trap with model graders. Three runs of one model, or two models from one family, reading one set of anchors, can agree at 90% because they share the same reading of the anchors. The agreement measures consistency. Only a comparison with an independent judgment, made without seeing the grades, measures whether the grades are right.

Example: three graders all give "a negative test must assert why it failed" importance 8. They agree. A senior engineer ranks it last, as too obvious to quiz. The grades were reliable and, for that reader, not valid.

## In this repo

### Map

| Check | Measures | Where |
|---|---|---|
| Blind graders agree with each other | Reliability | `c905ded:evals/grader-runs/README.txt:L4-13`, runs 1-4 and 6 |
| Grades agree with the developer's own order | Validity | `evals/golden-set.json`, `evals/holdout-601fbf50.json` |

DESIGN states the limit directly (`c905ded:DESIGN.md:L135`):

```
Agreement shows reliability only: graders share one model family and one set of anchors.
```

### Traced flow: the example above, from the repo

1. Run 5: three blind graders (two Opus, one Sonnet) grade the notes of the golden and hold-out sessions (`c905ded:evals/grader-runs/README.txt:L11`).
2. Every source gives "A negative test must assert why it failed" importance 8: high reliability ([ADR 0085](../../decisions/0085-grade-a-knowledge-level-per-note-the-user-s-chosen-level-rou.md)).
3. The developer, rating blind, ranks it last: too obvious for a senior. Against the developer's order, the hold-out scores 59% for the grader median, and 75% without that one note.
4. The grades measured what a gap would cost, not whether *this reader* has the gap. Decision: **grade a knowledge level per note** ([ADR 0085](../../decisions/0085-grade-a-knowledge-level-per-note-the-user-s-chosen-level-rou.md)). A new `level` grade says who already knows the concept; a note below the reader's configured level starts unchecked instead of being quizzed.

The validity check had to be built to be independent. Decision: **the blind hold-out rates extracted titles** ([ADR 0069](../../decisions/0069-the-blind-hold-out-rates-extracted-titles-not-a-raw-session.md)): a subagent extracts a session the rubric was never tuned on, and the developer rates titles and explanations with no grades shown. The cost it names: the developer sees only what the extractor found, so it cannot measure recall.

## Footnotes

- The golden set first came from one session and was mostly Pydantic; it was replaced with notes from three sessions of different kinds ([ADR 0079](../../decisions/0079-replace-the-golden-set-with-notes-from-three-sessions-of-dif.md)). A validity set that covers one topic validates one topic.

## Sources

- [McHugh 2012, Interrater reliability: the kappa statistic § Theoretical issues in measurement of rater reliability](https://pmc.ncbi.nlm.nih.gov/articles/PMC3900052/#sec2), accessed 2026-12-18
