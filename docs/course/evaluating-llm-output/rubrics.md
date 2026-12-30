# Rubrics

## The concept

A test can assert `output == expected` when there is one right answer. A support reply, a summary or a code review has many acceptable answers and many bad ones, so there is nothing to compare against. Asked "is this good?", two graders, or one model on two runs, give different answers for reasons nobody can see.

### What a rubric is

A rubric is the written instruction a grader follows to turn a judgment into a grade: which qualities to grade, the scale for each, and what each level of the scale means. Anthropic's guide to grading recommends one whenever the grader is a model: detailed and clear criteria, an output that is a label or a number on a fixed scale rather than free-form opinion, and reasoning before the score ([Define success criteria and build evaluations § Tips for LLM-based grading](https://platform.claude.com/docs/en/test-and-evaluate/define-success#tips-for-llm-based-grading)). A rubric is used in four stages:

1. **Define dimensions.** Name each quality you grade separately, such as correctness and tone. A use case often needs several (same section).
2. **Anchor the levels.** For each dimension, describe each level of the scale in terms a grader can check against the case. An anchor is that description: "3 = the reply gives every step needed to reset the password" is one; "3 = excellent" is not.
3. **Grade.** The grader reads one case and the anchors, writes a reason, then picks a level. Its output is data in a fixed shape, so code validates it like any model output.
4. **Combine.** Code turns the grades into the verdict or score you report, by a rule written once.

A grader's answer to a two-dimension rubric for a password-reset reply, validated with a Pydantic model (see [Models and types](../data-validation-with-pydantic/models-and-types.md)) and combined into a verdict:

```
class Grade(BaseModel):
    reason: Annotated[str, Field(min_length=1)]
    grade: Annotated[int, Field(ge=0, le=3, strict=True)]

class Verdict(BaseModel):
    correctness: Grade
    tone: Grade

v = Verdict.model_validate_json(raw)
print(v.correctness.grade, v.tone.grade)
print("pass" if v.correctness.grade >= 2 and v.tone.grade >= 2 else "fail")
```

```
2 3
pass
```

Here `raw` held `{"correctness": {"reason": "Gives the right reset steps but omits the 2FA case.", "grade": 2}, "tone": {"reason": "Polite, no blame.", "grade": 3}}`. A grader that skips its reason, writes a word for a grade and goes off the scale is refused before its grades count:

```
missing ('correctness', 'reason')
int_type ('correctness', 'grade')
less_than_equal ('tone', 'grade')
```

**What an assertion does not do.** Code-based grading, such as an exact match or a key phrase in the output, is the fastest and most reliable kind, and Anthropic's guide says to prefer it; but it "lacks nuance for more complex judgments" ([§ Grade your evaluations](https://platform.claude.com/docs/en/test-and-evaluate/define-success#grade-your-evaluations)). An assertion needs the answer in advance. A rubric needs only a description of what each level looks like, so it can grade outputs nobody wrote down beforehand.

### Rules

**Each dimension measures one thing.** If one scale mixes two criteria, a grader facing a case where they disagree picks one, and two graders may pick differently. Say a "severity" anchor reads "3 = a correctness bug". A crash that shows on the first run and takes one line to fix is a correctness bug, but it is cheap. One grader reads the anchor as harm type and gives 3; another reads it as cost and gives 1. Split the two criteria into two dimensions, or keep one as the scale and turn the other into examples under each level.

**Anchors are tests a grader can apply, not adjectives.** Without clear scoring guidelines, ratings drift toward what the rater expects to see ([Inter-rater reliability § Disagreement](https://en.wikipedia.org/wiki/Inter-rater_reliability#Disagreement)). Prefer a count or an observable event: "used by half or more of the entry points" rather than "widely used". If two graders with the same facts count different things, the anchor has not said what to count.

**The output is a level on the scale, nothing else.** Ask for `correct`/`incorrect` or a 1-5 integer, as the guide says, and reject anything else as above. A grade that is free text cannot be validated, compared between graders, or combined by code.

**The reason comes before the grade.** The guide asks the grader to reason before it scores, which "increases evaluation performance, particularly for tasks requiring complex judgment". A model writes its output in order, so put the `reason` key first in the output shape. The reasons are also how you debug a disagreement: two graders who split on a grade usually describe two different cases in their reasons.

**Combine in code, so the rule can change without regrading.** Grades are the expensive part; the rule that turns them into a verdict is cheap. Stored grades for three replies as `(correctness, tone)`, under a strict rule and then a lenient one:

```
grades = {"reply-1": (2, 3), "reply-2": (3, 1), "reply-3": (1, 3)}
print({k: c >= 2 and t >= 2 for k, (c, t) in grades.items()})
print({k: c >= 2 for k, (c, t) in grades.items()})
```

```
{'reply-1': True, 'reply-2': False, 'reply-3': False}
{'reply-1': True, 'reply-2': True, 'reply-3': False}
```

Changing the rule changed `reply-2`'s verdict without a single new grader call. A grader asked for one overall verdict would have to grade every case again.

## In this repo

Every concept note is graded by the model that extracts it, on four 0-3 dimensions with a reason before each grade, and code combines three of them into `importance`, which picks the notes to quiz when there are more notes than question slots. The anchors live in one table in DESIGN.md (`6c3f50b:DESIGN.md:L118-122`); the skill prompt and the blind graders' specs repeat them.

### Map

| Piece | Code | Job |
|---|---|---|
| Dimensions and anchors | `6c3f50b:DESIGN.md:L118-122` | `usage`, `gap_cost`, `centrality`, each 0-3 with every level described. |
| Grade shape | `Grade` (`6c3f50b:learning_curve/models.py:L145-149`) | `reason` before `grade`; `grade` a strict integer from 0 to 3. |
| All four dimensions | `Rubric` (`6c3f50b:learning_curve/models.py:L152-158`) | `usage`, `gap_cost`, `centrality` and `level`, each a `Grade`. |
| Combine | `Rubric.importance` (`6c3f50b:learning_curve/models.py:L160-163`) | (`usage` + `centrality`) × `gap_cost`, 0-18. |
| Prompt | `6c3f50b:skills/learning-curve/SKILL.md:L70` | Reason first, then grade, each note against the anchors. |

### Traced flow: grading one note's `gap_cost`

1. **Define dimensions.** `gap_cost` asks one question: what it costs to recover once the gap shows (`6c3f50b:DESIGN.md:L121`). Harm types appear only as examples under the levels (`6c3f50b:DESIGN.md:L126`).
2. **Anchor the levels.** 0 nothing, 1 a local fix found at once, 2 a module reworked or an undoable user-facing bug, 3 redesign, migration or irreversible damage (`6c3f50b:DESIGN.md:L121`).
3. **Grade.** The skill asks for the scenario first, what the developer would get wrong and how it would surface, then the grade (`6c3f50b:skills/learning-curve/SKILL.md:L83`). The model writes `{"reason": "...", "grade": 2}`, and `Grade` rejects a missing reason or a grade that is not an integer from 0 to 3 (`6c3f50b:learning_curve/models.py:L145-149`).
4. **Combine.** Code computes importance; the model never states a total (`6c3f50b:learning_curve/models.py:L160-163`):

   ```
   @property
   def importance(self) -> int:
       """Exposure times severity, 0-18: (usage + centrality) * gap_cost; see DESIGN.md §4."""
       return (self.usage.grade + self.centrality.grade) * self.gap_cost.grade
   ```

### How the rubric got here

Each rule above was a decision, made when blind graders split:

- **The model answers, code combines** ([ADR 0036](../../decisions/0036-the-llm-answers-rubric-questions-code-computes-importance.md), since superseded by [ADR 0076](../../decisions/0076-importance-becomes-three-graded-dimensions-not-a-first-yes-l.md)). A holistic 1-4 grade was rejected as prone to drift; scores built in code can be re-tuned without new model calls.
- **Graded dimensions, not a yes/no ladder** ([ADR 0076](../../decisions/0076-importance-becomes-three-graded-dimensions-not-a-first-yes-l.md)). One ladder forced three different questions into one order, and lockfiles outranked the validators the app is built on.
- **Exposure times severity** ([ADR 0077](../../decisions/0077-importance-is-exposure-times-severity.md)), over a plain sum or a doubled `gap_cost`: in a product, a `gap_cost` of 0 makes importance 0 whatever the other grades.
- **One scale per dimension** ([ADR 0078](../../decisions/0078-gap-cost-grades-recovery-cost-with-harm-types-as-examples.md)). "3 = correctness" mixed harm type with recovery cost, and blind graders split on it. `gap_cost` became recovery cost alone, with harm types as examples under each level. Exact agreement on `gap_cost` rose from 11 to 19 of 21 notes (`6c3f50b:evals/grader-runs/README.txt:L5-6`).
- **A countable unit** ([ADR 0081](../../decisions/0081-usage-grades-the-share-of-entry-points-that-run-through-a-co.md)). Graders counted different things for the same fact, one branch versus three CLIs. `usage` became the share of entry points, and its exact agreement rose from 10 to 19 of 21 (`6c3f50b:evals/grader-runs/README.txt:L6-7`).

Notes: [Write the reason before the verdict](../../concepts/write-the-reason-before-the-verdict.md), [An operational definition makes two graders agree](../../concepts/an-operational-definition-makes-two-graders-agree.md), [Give each graded dimension one scale; harm types become examples](../../concepts/give-each-graded-dimension-one-scale-harm-types-become-examp.md), [Exposure times severity: a product lets a zero veto, a sum compensates](../../concepts/exposure-times-severity-a-product-lets-a-zero-veto-a-sum-com.md), [Too obvious is not unimportant: grade knowledge level apart from importance](../../concepts/too-obvious-is-not-unimportant-grade-knowledge-level-apart-f.md)

## Footnotes

- `centrality` is graded per category, notes side by side, with at most two 3s (`6c3f50b:DESIGN.md:L127`, [ADR 0083](../../decisions/0083-centrality-replaces-leverage-judged-per-category-with-a-cap.md)): counting dependents had clustered the old `leverage` grade at 2 (41 of 60 notes), and grading side by side under a cap spreads the grades.
- `Grade.grade` is `strict=True`, so `"2"` and `true` are not grades (`6c3f50b:learning_curve/models.py:L149`); see [Strict vs lax](../data-validation-with-pydantic/strict-vs-lax.md).

## Sources

- [Define success criteria and build evaluations § Tips for LLM-based grading](https://platform.claude.com/docs/en/test-and-evaluate/define-success#tips-for-llm-based-grading), accessed 2026-12-27
- [Define success criteria and build evaluations § Grade your evaluations](https://platform.claude.com/docs/en/test-and-evaluate/define-success#grade-your-evaluations), accessed 2026-12-27
- [Inter-rater reliability § Disagreement](https://en.wikipedia.org/wiki/Inter-rater_reliability#Disagreement), accessed 2026-12-27
