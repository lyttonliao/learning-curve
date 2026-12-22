# Evaluating LLM output

Chapter 2 checked that model output is well formed and cites real lines. That cannot tell whether a *judgment* is right: whether a note's `gap_cost` should be 2 or 3, whether a concept is a senior's or a beginner's. Those grades decide which notes a reader sees and in what order. This chapter is how the repo measures grades that have no right answer to check against, and how far to trust the numbers.

## What the topic is made of

An evaluation needs success criteria that are specific and measurable ([Define success criteria and build evaluations § Define your success criteria](https://platform.claude.com/docs/en/test-and-evaluate/define-success#define-your-success-criteria)), and a way to grade against them. For judgment calls the grader is a person or a model, and then the grader needs checking too:

| Question | Idea |
|---|---|
| What exactly is being graded, on what scale? | Rubrics |
| Do graders give the same answer? Is the answer right? | Reliability vs validity |
| How much do two graders agree, beyond chance? | Inter-rater agreement |
| Is a grader systematically off, or flattered by its test? | Calibration bias |

## Sections

1. [Rubrics](rubrics.md) (used)
2. [Reliability vs validity](reliability-vs-validity.md) (used)
3. [Inter-rater agreement](inter-rater-agreement.md) (used)
4. [Calibration bias](calibration-bias.md) (used)

## Sources

- [Define success criteria and build evaluations § Define your success criteria](https://platform.claude.com/docs/en/test-and-evaluate/define-success#define-your-success-criteria), accessed 2026-12-18
