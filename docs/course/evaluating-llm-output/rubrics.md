# Rubrics

## The concept

A rubric turns a judgment into a grade on a defined scale, with each level described. Anthropic's tips for LLM-based grading ([Define success criteria and build evaluations § Tips for LLM-based grading](https://platform.claude.com/docs/en/test-and-evaluate/define-success#tips-for-llm-based-grading)):

- **Detailed, clear rubrics**, specific enough to decide a case ("the answer should always mention 'Acme Inc.' in the first sentence").
- **Empirical or specific output**: `correct`/`incorrect`, or a 1-5 scale, not free-form opinion.
- **Reasoning before the score**, which "increases evaluation performance, particularly for tasks requiring complex judgment".

The levels need **anchors**: a description of what each grade means, concrete enough that two graders reading the same case land on the same grade. "3 = important" is not an anchor. "3 = half or more of the entry points run through it" is.

Two more design choices matter. Each dimension should measure one thing: a scale that mixes two criteria splits graders who weigh them differently. And combining dimensions into a score is better done in code than by the grader, so the formula can change without regrading.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Anchors | `c905ded:DESIGN.md:L118-122` | `usage`, `gap_cost`, `centrality`, each 0-3 with every level described. |
| Grade shape | `Grade` (`c905ded:learning_curve/models.py:L145-149`) | `reason` before `grade`; `grade` strict 0-3. |
| Combination | `Rubric.importance` (`c905ded:learning_curve/models.py:L160-163`) | (`usage` + `centrality`) × `gap_cost`, 0-18. |
| Prompt | `c905ded:skills/learning-curve/SKILL.md:L70` | Reason first, then grade, each note against the anchors. |

### Traced flow: grading one note's `gap_cost`

1. The skill asks for the scenario first (`c905ded:skills/learning-curve/SKILL.md:L83`): what the developer would get wrong and how it would surface, then the grade. Two graders who disagree then disagree visibly, in the scenario.
2. The model reads the anchor (`c905ded:DESIGN.md:L121`): 0 nothing, 1 a local fix found at once, 2 a module reworked or an undoable user-facing bug, 3 redesign, migration or irreversible damage.
3. It writes `{"reason": "...", "grade": 2}`. `Grade` keeps the field order and rejects a non-integer (`c905ded:learning_curve/models.py:L145-149`).
4. Code computes importance (`c905ded:learning_curve/models.py:L160-163`):

   ```
   @property
   def importance(self) -> int:
       """Exposure times severity, 0-18: (usage + centrality) * gap_cost; see DESIGN.md §4."""
       return (self.usage.grade + self.centrality.grade) * self.gap_cost.grade
   ```

The rubric got here in steps, each a decision:

- **The model answers, code combines** ([ADR 0036](../../decisions/0036-the-llm-answers-rubric-questions-code-computes-importance.md), since superseded by [ADR 0076](../../decisions/0076-importance-becomes-three-graded-dimensions-not-a-first-yes-l.md)). A holistic 1-4 grade was rejected as prone to drift; scores built in code can be re-tuned without new model calls.
- **Graded dimensions, not a yes/no ladder** ([ADR 0076](../../decisions/0076-importance-becomes-three-graded-dimensions-not-a-first-yes-l.md)). One ladder forced three different questions into one order, and lockfiles outranked the validators the app is built on.
- **Exposure times severity** ([ADR 0077](../../decisions/0077-importance-is-exposure-times-severity.md)), over a plain sum or a doubled `gap_cost`.
- **One scale per dimension** ([ADR 0078](../../decisions/0078-gap-cost-grades-recovery-cost-with-harm-types-as-examples.md)). "3 = correctness" mixed harm type with recovery cost, and blind graders split on it. `gap_cost` became recovery cost alone, with harm types as examples under each level.
- **A countable unit** ([ADR 0081](../../decisions/0081-usage-grades-the-share-of-entry-points-that-run-through-a-co.md)). Graders counted different things for the same fact, one branch versus three CLIs. `usage` became the share of entry points.

## Footnotes

- `centrality` is graded per category, notes side by side, with at most two 3s (`c905ded:DESIGN.md:L127`, [ADR 0083](../../decisions/0083-centrality-replaces-leverage-judged-per-category-with-a-cap.md)): counting dependents had clustered the old `leverage` grade at 2 (41 of 60 notes), and grading side by side under a cap spreads the grades.

## Sources

- [Define success criteria and build evaluations § Tips for LLM-based grading](https://platform.claude.com/docs/en/test-and-evaluate/define-success#tips-for-llm-based-grading), accessed 2026-12-18
