# Recording decisions

## The concept

Six months after a team picks a library, a cap or a file format, someone new asks why. The code shows what was chosen, not the options that lost or the constraint that settled it. Without that, the newcomer can only accept the choice blindly or change it blindly, and Michael Nygard argues that both are risky: a choice kept after its reason is gone slows the project, and a choice reversed without knowing its reason can break the requirement it protected ([Nygard, Documenting Architecture Decisions § Context](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions#context)).

### What an architecture decision record is

An architecture decision record (ADR) is a short text file about one significant decision: the forces that shaped it, what was decided, and what follows from it ([Nygard § Decision](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions#decision)). The files are numbered in order and kept in the repository. Together they form the decision log, which shows how the project came to its current shape ([AWS, ADR process](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html#adr-process)). "Significant" means the decision affects structure, quality attributes such as security or speed, dependencies, interfaces, or tools, or it is hard to reverse.

A record has a few fixed parts. In Nygard's format they are a **title** (a short noun phrase), the **context** (the forces at play, stated as facts), the **decision** ("We will …"), a **status**, and the **consequences** (all of them, negative ones included). Microsoft's guidance adds the **options considered** and the tradeoffs ([Azure, Maintain an ADR § Suggested characteristics](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record#suggested-characteristics-of-an-individual-record)).

Each record goes through a lifecycle, marked by its status ([AWS, ADR process § ADR adoption process](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html#adoption)):

1. **Propose.** Someone writes the record with status `Proposed`.
2. **Decide.** The team reviews it. It becomes `Accepted`, or `Rejected` with the reason written down so the question is not debated again.
3. **Supersede.** Later, a new record reverses or replaces it. The old record's status becomes `Superseded`, with a link to the new one.

A small record, `docs/decisions/0007-cache-sessions-in-process-memory.md`:

```
# 0007. Cache sessions in process memory

Status: accepted

## Context
One app server; every request looks its session up in Postgres, 40% of database load.

## Options considered
- In-process dict (chosen): no new service; sessions are lost on restart.
- Redis: shared across servers; one more service to run and monitor.

## Decision
We will cache sessions in a dict inside the app process.

## Consequences
Users are logged out on every deploy. A second app server would split the cache.
```

Here is how it fails. A year later the team adds a second server and moves sessions to Redis. If someone edits 0007 in place to say "Redis", the log now claims the team always used Redis. The record of why the dict was right for one server is gone, and so is the date it stopped being right.

**What a commit message does not do.** A commit message also records a reason, but it explains one diff and is found only by someone who knows which commit to look at. An ADR records one decision, and that decision may span many commits or none. The ADRs sit together in one directory, so a reader can skim the titles and find the current choice on each question.

### Rules

**Never edit an accepted record; supersede it.** Once a record is accepted or rejected, treat it as immutable. A change of mind is a new record, and only the old record's status changes ([AWS, ADR process § ADR review process](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html#review)). Microsoft calls the log append-only: write a record that supersedes the original "and link the two together" ([Azure § Implement an ADR](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record#implement-an-adr)). In the example, 0008 "Store sessions in Redis" says in its context that a second server split the cache, and 0007's status becomes `superseded by 0008`. Both stay readable.

**Number in order and never reuse a number.** Nygard: "Numbers will not be reused." A superseding link is a number, so if a number later named a different record, every link to it would point at the wrong decision.

**Write down the options that lost and the costs of the winner.** A reader who wants to reverse the decision needs to know what was weighed, not only what won. Nygard asks for all the consequences, "not just the 'positive' ones". In the example, "users are logged out on every deploy" is the line that tells a reader the cost was known and accepted.

**Say how confident you are, and what would reopen the decision.** Some decisions are made with little evidence. Microsoft's guidance is to record that low confidence, because it is "useful for future reconsideration" ([Azure § Suggested characteristics](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record#suggested-characteristics-of-an-individual-record)). "Revisit later" gives no one a reason to act. A trigger names an event anyone can observe: "a second app server is added". When the event happens, the record says what to reconsider, and the new record cites the trigger as its context.

**Keep the rationale in the record.** A decision recorded without its justification loses value, because no one can tell whether it still applies after circumstances change (same section). Link to longer design notes if needed, but make sure the record makes sense without them.

## In this repo

Every decision in the repo is an ADR in `docs/decisions/`: 103 at `6c3f50b`, of which 12 are `provisional` and 9 superseded. The repo-wide convention is that an ADR is never written by hand. It is a JSON `Decision` that a CLI validates and then renders, so every record has the same parts, and the rules above are checks the code runs rather than habits.

### Map

| Code | Job |
|---|---|
| `models.Decision` | The record's parts: `context`, at least two `options_considered`, `chosen`, `tradeoffs`, `status`, optional `upgrade_trigger`, `source` (`6c3f50b:learning_curve/models.py:L109-120`) |
| `models.Status` | `provisional`, `accepted` or `superseded-by-NNNN`; no free text (`6c3f50b:learning_curve/models.py:L18-20`) |
| `Decision.check_upgrade_trigger` | Rejects a provisional decision with no trigger (`6c3f50b:learning_curve/models.py:L129-134`) |
| `adr.next_number` | Highest existing number plus one (`6c3f50b:learning_curve/adr.py:L18-27`) |
| `adr.render`, `adr.write_adr` | Markdown with frontmatter; creates `NNNN-slug.md` with mode `"x"` (`6c3f50b:learning_curve/adr.py:L30-90`) |
| `decision` skill | Writes the ADR from what the user states, never from the model's guesses (`6c3f50b:skills/decision/SKILL.md:L10`) |

### Traced flow: a provisional cap, its trigger, its replacement

1. **Propose and decide.** ADR 0023, written `provisional` in commit `380a43d`, capped each digest entry at 2,000 characters, keeping the head. It named its trigger in the frontmatter: "Extraction misses decisions stated at the end of a long message (switch to head+tail)…" (`6c3f50b:docs/decisions/0023-cap-each-digest-entry-at-2-000-characters-keeping-the-head.md:L7`). Its tradeoffs line states the known cost: "head-only clipping loses a conclusion stated at the end" (`6c3f50b:docs/decisions/0023-cap-each-digest-entry-at-2-000-characters-keeping-the-head.md:L27`).
2. **Validate.** The record could not have been stored without that trigger. The same check rejects any provisional payload that omits it:

   ```
   if self.status == "provisional" and self.upgrade_trigger is None:
       raise ValueError("upgrade_trigger is required when status is provisional")
   ```

   (`6c3f50b:learning_curve/models.py:L132-133`). `validate` prints it as JSON with `loc: []` and exits 1.
3. **Trigger fires.** Once concept notes came into scope, the cap cut 27 long explanations, and clipping the tail lost conclusions. ADR 0029 opens its context with exactly that and chooses an 8,000-character head+tail guard (`6c3f50b:docs/decisions/0029-cap-digest-entries-at-an-8-000-character-head-tail-guard.md:L13`).
4. **Supersede.** Only 0023's status line changed, to `superseded-by-0029` (`6c3f50b:docs/decisions/0023-cap-each-digest-entry-at-2-000-characters-keeping-the-head.md:L5`). The `learning-curve` skill does this step after the new ADR is written, and only once the user agrees (`6c3f50b:skills/learning-curve/SKILL.md:L130`). The `Status` pattern accepts only `superseded-by-` followed by four digits, so the link is always a number.

A trigger can also fire without reversing the decision. ADR 0006 chose argparse until a CLI needed subcommands. When `course` and `code` gained them, ADR 0099 reconsidered and kept argparse (`6c3f50b:docs/decisions/0099-keep-argparse-for-clis-with-subcommands.md:L13`). 0006 is still superseded: the decision now in force is the one made with subcommands in view.

The rationale rule shaped the `decision` skill: "Never propose options, tradeoffs or an upgrade trigger the user did not give" (`6c3f50b:skills/decision/SKILL.md:L36`). A model asked to fill a template will invent a plausible reason, and the log would then record a reason nobody held.

Notes: [Supersede an ADR by its status; never edit its text](../../concepts/supersede-an-adr-by-its-status-never-edit-its-text.md), [A provisional decision names the trigger that reopens it](../../concepts/a-provisional-decision-names-the-trigger-that-reopens-it.md), [A recorded decision takes its rationale only from the person who made it](../../concepts/a-recorded-decision-takes-its-rationale-only-from-the-person.md), [Next ADR number is highest + 1, not count + 1](../../concepts/next-adr-number-is-highest-1-not-count-1.md)

## Footnotes

- `next_number` takes the highest number plus one, not the file count, so a gap in `0001`, `0002`, `0004` gives 5, not a taken 4 (`6c3f50b:tests/test_adr.py:L25-27`). Deleting the highest file would reuse its number; ADRs are never deleted.
- Two concurrent writers can pick the same number. Mode `"x"` refuses the second file, and the race is accepted as a `shortcut:` (`6c3f50b:learning_curve/adr.py:L86-88`); see [Create-or-fail](../safe-file-writes/create-or-fail.md).
- Decisions about the order of work cite the goal they serve. ADR 0060 put "notes written through the skill", Phase 0's exit criterion, ahead of chapter tooling (`6c3f50b:docs/decisions/0060-write-real-notes-before-building-chapter-labels-and-the-lear.md:L13`). Scrum calls such a shared bar the Definition of Done ([Scrum Guide § Commitment: Definition of Done](https://scrumguides.org/scrum-guide.html#commitment-definition-of-done)).
- The repo's statuses differ from Nygard's: no `proposed` or `rejected`, because a decision is recorded after the user has made it. `provisional` is the repo's mark for low confidence.

## Sources

- [Nygard, Documenting Architecture Decisions § Context](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions#context), accessed 2026-12-29
- [Nygard, Documenting Architecture Decisions § Decision](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions#decision), accessed 2026-12-29
- [AWS Prescriptive Guidance, ADR process](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html#adr-process), accessed 2026-12-29
- [AWS Prescriptive Guidance, ADR process § ADR adoption process](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html#adoption), accessed 2026-12-29
- [AWS Prescriptive Guidance, ADR process § ADR review process](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html#review), accessed 2026-12-29
- [Azure Well-Architected, Maintain an ADR § Implement an ADR](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record#implement-an-adr), accessed 2026-12-29
- [Azure Well-Architected, Maintain an ADR § Suggested characteristics of an individual record](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record#suggested-characteristics-of-an-individual-record), accessed 2026-12-29
- [Scrum Guide § Commitment: Definition of Done](https://scrumguides.org/scrum-guide.html#commitment-definition-of-done), accessed 2026-12-29
