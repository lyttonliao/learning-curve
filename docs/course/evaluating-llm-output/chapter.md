# Evaluating LLM output

Some model output has a right answer that code can check: a JSON shape, a citation that resolves, an exact label. Much of it does not: whether a summary is faithful, whether a reply is polite, how important a concept is. To improve a prompt or swap a model you still need a number for those judgments, and a reason to believe the number.

## The model

An evaluation is a fixed set of cases, a grader, and success criteria the grader applies to each case ([Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/define-success#define-your-success-criteria)). Good criteria are specific and measurable: "an F1 score of at least 0.85 on a held-out test set", not "classifies sentiment well". Where code can apply the criteria, code grades. Where the criteria are a judgment, the grader is a person or a model, and it reads a **rubric**: the scale and what each level means. A judging grader is itself a measuring instrument, so it needs the checks any instrument needs. Is it **reliable**, giving the same grade again from another grader or on a second run? Is it **valid**, matching an independent reference you trust? Reliability between two graders is measured as **agreement beyond chance**. Validity breaks when a grader or the test set leans one way, which is **bias**.

| Part of the model | Question | Section |
|---|---|---|
| Criteria, written for a grader | What is graded, on what scale, and how is a grade turned into a verdict? | Rubrics |
| The two checks on a grader | Does it repeat itself, and is it right? | Reliability vs validity |
| Reliability, measured | How much do two graders agree beyond what chance gives? | Inter-rater agreement |
| Validity, threatened | Is the grader, or the test, off in one direction? | Calibration bias |

This repo uses a model as a grader: every concept note carries four 0-3 grades, and code computes from them which notes get quizzed. The grades were checked in six grader runs, blind graders against each other and against the developer's own labels. The sections show how those runs were set up, what they measured, and what each one could not measure.

## Sections

1. [Rubrics](rubrics.md) (used): criteria written for a grader.
2. [Reliability vs validity](reliability-vs-validity.md) (used): the two checks on a grader.
3. [Inter-rater agreement](inter-rater-agreement.md) (used): reliability, measured, with Cohen's kappa.
4. [Calibration bias](calibration-bias.md) (used): validity, threatened by a grader or a test set that leans.

Earlier chapters cover the checks code can make: [Trusting LLM output](../trusting-llm-output/chapter.md) validates shape and citations, and [Data validation with Pydantic](../data-validation-with-pydantic/chapter.md) the models that do it. This chapter starts where those checks run out.

## Sources

- [Define success criteria and build evaluations § Define your success criteria](https://platform.claude.com/docs/en/test-and-evaluate/define-success#define-your-success-criteria), accessed 2026-12-27
