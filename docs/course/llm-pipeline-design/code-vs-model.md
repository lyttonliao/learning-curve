# Code vs model

## The concept

A pipeline that hands every step to a language model is slow, costs tokens on each run, and can give a different answer to the same input. A pipeline that does everything in code cannot tell whether a paragraph states a decision or whether a bug report is urgent. Each step has to go to the side that can do it.

### What the split is

Every step in a pipeline is one of two kinds. A **deterministic** step gives the same output every time it gets the same input: copy a file, number a record, check a field against a schema. A **judgment** step needs to read meaning, and a model can answer it differently on different runs. Anthropic's tool-design guide puts the line there: a function call is "a contract between deterministic systems", and a tool is a contract between such a system and a "non-deterministic" agent ([Writing effective tools for agents § What is a tool?](https://www.anthropic.com/engineering/writing-tools-for-agents#what-is-a-tool)).

A pipeline built on this split runs in four stages:

1. **Gather.** Code collects the evidence: reads files, runs `git diff`, filters records.
2. **Judge.** The model answers narrow questions about that evidence, each in a fixed field.
3. **Check.** Code validates the answers against a schema before anything uses them. Anthropic calls such a check a "gate" between the steps of a prompt chain ([Building effective agents § Workflow: Prompt chaining](https://www.anthropic.com/engineering/building-effective-agents#workflow-prompt-chaining)).
4. **Compute and act.** Code turns the answers into numbers, files and decisions.

Anthropic calls a system like this a workflow, one where models and tools "are orchestrated through predefined code paths". Its advice is to find "the simplest solution possible", adding model steps only where they pay for themselves ([§ What are agents?](https://www.anthropic.com/engineering/building-effective-agents#what-are-agents), [§ When (and when not) to use agents](https://www.anthropic.com/engineering/building-effective-agents#when-and-when-not-to-use-agents)).

Here is a support queue as an example. The model reads each ticket and answers three yes/no questions, giving a reason first. Code then adds the weights of the "yes" answers:

```
answers = {"T-101": {"blocks_work": {"reason": "Login fails for every user", "answer": True},
                     "data_loss":   {"reason": "No data is mentioned",        "answer": False},
                     "paying":      {"reason": "Enterprise plan",              "answer": True}}, ...}
def priority(a, weights):
    return sum(w for q, w in weights.items() if a[q]["answer"])
```

```
{'blocks_work': 3, 'data_loss': 2, 'paying': 1} {'T-101': 4, 'T-102': 2}
{'blocks_work': 2, 'data_loss': 4, 'paying': 1} {'T-101': 3, 'T-102': 4}
```

The team later decides that data loss matters more than an outage. The second line re-ranks both tickets from the stored answers, without calling the model again.

Now suppose the model had instead been asked for "a priority from 1 to 10". Changing the policy would then mean asking again for every ticket, and the new numbers would mix the policy change with ordinary run-to-run noise. No stored field would show why T-102 moved.

**What a rules engine does not do.** A keyword rule such as "contains *lost* → data loss" is deterministic, but it cannot tell "I lost my password" from "rows were lost in the export". That difference is the judgment, and only the model can make it.

### Rules

**Give the model only the judgment.** Anything that follows from a rule runs in code. Code costs no tokens, gives the same answer every run, and can be unit-tested. A model asked to count, sort or number things spends context on the task and can still get it wrong.

**Store the answers; compute the score.** Keep the model's per-question answers and reasons, and derive totals, ranks and thresholds from them in code. Changing a weight or a cut-off is then a code change. Only rewording a question needs new model calls, because only then do the stored answers no longer fit.

**Let code gather the evidence the model judges.** Don't ask the model to find "what changed". Give it the diff that `git` computed and ask whether the change matters. Code is better at finding the evidence and the model is better at weighing it, so the gather step decides exactly what the model sees.

**Gate every model output before it is used.** A judgment arrives as text and can be malformed or invented. Validate its shape and its references in code, and feed the errors back; see [Validate, then retry](../trusting-llm-output/validate-then-retry.md).

**A judgment step needs its own evaluation.** Code steps are proven by tests. A model step can be wrong while every test passes, so measure it against cases with known answers; see [Evaluating LLM output](../evaluating-llm-output/chapter.md).

## In this repo

learning-curve splits every command along this line. Capture, numbering, validation and scoring are Python. Deciding what a session taught, and how important it is, is the job of a skill's prompt. The repo-wide convention: a skill calls the CLI for every step that has a rule.

### Map

| Step | Side | Code |
|---|---|---|
| Capture a session at exit | Code: a hook, no model | `6c3f50b:hooks/hooks.json:L8`, `6c3f50b:learning_curve/course.py:L194-214` |
| Find concepts and decisions in a digest | Model: `/learning-curve` | `6c3f50b:skills/learning-curve/SKILL.md:L39` |
| Grade each note on four questions | Model: a reason, then a 0-3 grade | `6c3f50b:learning_curve/models.py:L145-158` |
| Turn the grades into importance | Code; the skill says "never state a total yourself" | `6c3f50b:learning_curve/models.py:L160-163`, `6c3f50b:skills/learning-curve/SKILL.md:L95` |
| List notes whose cited code changed, with the diff | Code: `code drift` | `6c3f50b:learning_curve/code.py:L177-200` |
| Rule each lesson unchanged, changed or gone | Model: `/drift` | `6c3f50b:skills/drift/SKILL.md:L10` |

### Traced flow: a note's importance

1. **Gather.** `notes` validates a payload the skill staged from one session's digest (see [Data flow](../capstone-how-learning-curve-fits-together/data-flow.md)).
2. **Judge.** For each note, the model fills `usage`, `gap_cost`, `centrality` and `level`, each as `reason` then `grade`. The reason comes first so the model reasons before it grades (`6c3f50b:learning_curve/models.py:L146`).
3. **Check.** `grade` is a strict integer from 0 to 3, so `true` or `"2"` is rejected rather than coerced (`6c3f50b:learning_curve/models.py:L149`).
4. **Compute.** `importance` is a property, `(usage + centrality) * gap_cost` (`6c3f50b:learning_curve/models.py:L160-163`). It is never stored as a model answer. Decision: **the model answers questions; code computes importance** ([ADR 0036](../../decisions/0036-the-llm-answers-rubric-questions-code-computes-importance.md)). The options were code-only rules, which cannot tell core from mechanism; a holistic grade, whose scale drifts; and a second grading call, about 40% more tokens. The tradeoff accepted: "rewording a question forces re-extraction".

The drift review follows the same pattern. Decision: **code gathers, model judges** ([ADR 0092](../../decisions/0092-drift-review-code-gathers-the-diff-the-model-judges-the-less.md)). A diff cannot say whether a rename kept the lesson. A model cannot reliably find every note whose file changed. So `git diff --quiet` finds the candidates, and the model judges only those.

Notes: [Deterministic work is code; only judgment goes to the model](../../concepts/deterministic-work-is-code-only-judgment-goes-to-the-model.md), [Resolve a conflict when the information to resolve it exists](../../concepts/resolve-a-conflict-when-the-information-to-resolve-it-exists.md)

## Footnotes

- The hook is pure code because it runs while the session exits, where a model call would cost tokens and time on every session (`6c3f50b:hooks/hooks.json:L8`); see [Hooks](../building-claude-code-plugins/hooks.md).

## Sources

- [Writing effective tools for agents § What is a tool?](https://www.anthropic.com/engineering/writing-tools-for-agents#what-is-a-tool), accessed 2026-12-29
- [Building effective agents § What are agents?](https://www.anthropic.com/engineering/building-effective-agents#what-are-agents), accessed 2026-12-29
- [Building effective agents § When (and when not) to use agents](https://www.anthropic.com/engineering/building-effective-agents#when-and-when-not-to-use-agents), accessed 2026-12-29
- [Building effective agents § Workflow: Prompt chaining](https://www.anthropic.com/engineering/building-effective-agents#workflow-prompt-chaining), accessed 2026-12-29
