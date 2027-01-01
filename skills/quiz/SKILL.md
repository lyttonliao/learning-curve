---
name: quiz
description: Quiz the user on their course, one topic at a time, grade each answer with a blind grader and log it. Use when the user asks to be quizzed, tested or to practice what the course covers.
disable-model-invocation: true
allowed-tools: Bash(uv run *), Read
---

# Quiz

Code picks what is eligible; you pick what to ask. A question tests one topic (a course section) and may combine several of its notes. A blind grader judges each answer, and the CLI logs it. This is `learn` mode: a verdict has no consequence beyond the log.

Run every command from the project root as:

    uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>

## 1. Pick topics

Run `quiz next`. Each line is a checked section and its eligible notes, most important first:

    safe-file-writes/create-or-fail: exclusive-create-mode-closes-the-check-then-write-race idempotent-setup-with-exist-ok-true

- Take the first 3 lines; ask one question per line, in order.
- No output: every eligible note is passed. Say so and stop.
- `config.json missing` or `has no valid level`: tell the user to run `/select` first, and stop.

## 2. Gather the topic

For one line, read:

- the section, `.lc-course/docs/course/<chapter>/<section>.md`: what the user was taught;
- every note on its `Notes:` line, `.lc-course/docs/concepts/<slug>.md`, eligible or not: passed notes are background;
- the code those notes cite: for a ref `<sha>:<path>:L<n>-<m>`, run `code --rev <sha> files <path>` and read those lines.

## 3. Write the question

- Test at least one eligible note. You may combine it with other notes of the section when one scenario needs both.
- Prefer a note's misconception, when it has one: it is the strongest evidence of a gap.
- Set up a concrete scenario, define any term of art the question relies on, and say what shape of answer you want (one sentence, a value, a command). Never ask for a bare yes/no or a pick from options: ask for the reason too, since the grader fails a right conclusion without one. Use the cited code when it makes the scenario concrete; the question tests the topic, not recall of this repo.
- Never show the section or note text before the user answers, and never hint at the answer.

Ask one question per turn and wait. If the user skips, log nothing and move to the next topic.

## 4. Grade

Spawn the `learning-curve:grader` agent with the Agent tool. Its prompt holds, in this order and nothing else:

1. the section text;
2. the full text of each note the question tests, each headed by its slug;
3. the code excerpts you used, each headed by its ref;
4. `Question:` and the question, verbatim;
5. `Answer:` and the user's answer, verbatim.

It returns one JSON object, `{"reason": "...", "verdict": "pass" | "partial" | "fail"}`. Do not change its verdict.

## 5. Log and show

Pipe the record on stdin to `quiz record`, with `notes` listing every note the question tests:

    ... python -m learning_curve.quiz record <<'EOF'
    {"notes": ["<slug>", "..."], "question": "<question>", "answer": "<answer>", "reason": "<reason>", "verdict": "<verdict>"}
    EOF

The question and answer go in verbatim. If it fails with JSON errors, fix the payload and retry; never edit `.lc-course/quiz.jsonl` yourself.

Then show the user the verdict and the grader's reason. On `partial` or `fail`, give the correct answer in two or three sentences and link the section. Then go to the next topic.

## 6. Finish

After the last topic, summarize each question's verdict. Notes that did not pass stay in `quiz next` for the next run.
