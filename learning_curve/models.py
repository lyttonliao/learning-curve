"""Pydantic models for Claude's JSON output: the trust boundary before anything is written."""

import datetime as dt
import re
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, model_validator


class Strict(BaseModel):
    """Base model: unknown keys are errors and strings are trimmed."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


NonEmpty = Annotated[str, Field(min_length=1)]
Slug = Annotated[str, Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")]
Status = (
    Literal["provisional", "accepted"] | Annotated[str, Field(pattern=r"^superseded-by-\d{4}$")]
)

# Full-match patterns per source kind. Transcript groups: 1 = start line, 2 = end line or None.
_SHAS = re.compile(r"[0-9a-fA-F]{4,40}(?:\s+[0-9a-fA-F]{4,40})*")
_REF_PATTERNS: dict[str, re.Pattern[str]] = {
    "transcript": re.compile(r"[\w-]+:L(\d+)(?:-(\d+))?"),
    "pr": re.compile(r"#\d+|https?://\S+"),
    "commit": _SHAS,
    "inferred": _SHAS,
}


class Option(Strict):
    """An alternative that was weighed."""

    name: NonEmpty
    summary: NonEmpty


class Source(Strict):
    """Evidence for a record.

    `ref` format depends on `kind`: `<session_id>:L<n>[-<m>]` for a transcript, `#42` or a URL
    for a pull request, one or more commit SHAs for a commit or when inferred from history.
    """

    kind: Literal["transcript", "pr", "commit", "inferred"]
    ref: NonEmpty

    @model_validator(mode="after")
    def check_ref_matches_kind(self) -> Self:
        """Reject a `ref` that does not fit its `kind`, or a reversed line range."""
        match = _REF_PATTERNS[self.kind].fullmatch(self.ref)
        if not match:
            raise ValueError(f"ref {self.ref!r} is not a valid {self.kind} ref")
        if self.kind == "transcript" and match[2] and int(match[2]) < int(match[1]):
            raise ValueError(f"ref {self.ref!r} has its line range reversed")
        return self

    @model_validator(mode="after")
    def check_ref_is_entry_marker(self, info: ValidationInfo) -> Self:
        """Require both ends of a transcript ref to be entry markers in that session's digest.

        Reads `context={"markers": {session_id: set[int]}}`. Skipped without a context, so every
        CLI that loads a transcript ref must pass one.
        """
        if not info.context or self.kind != "transcript":
            return self
        session, lines = self.ref.split(":L")
        valid = info.context["markers"].get(session, set())
        for n in lines.split("-"):
            if int(n) not in valid:
                raise ValueError(f"ref {self.ref!r}: L{n} is not an entry in the digest")
        return self


class Decision(Strict):
    """An architecture decision record (ADR)."""

    title: NonEmpty
    date: dt.date
    status: Status
    context: NonEmpty
    options_considered: Annotated[list[Option], Field(min_length=2)]
    chosen: NonEmpty
    tradeoffs: NonEmpty
    upgrade_trigger: NonEmpty | None = None
    source: Source

    @model_validator(mode="after")
    def check_valid_chosen(self) -> Self:
        """Require `chosen` to name one of the options exactly."""
        if not any(option.name == self.chosen for option in self.options_considered):
            raise ValueError(f"chosen {self.chosen!r} is not a valid option")
        return self

    @model_validator(mode="after")
    def check_upgrade_trigger(self) -> Self:
        """Require `upgrade_trigger` for a provisional decision."""
        if self.status == "provisional" and self.upgrade_trigger is None:
            raise ValueError("upgrade_trigger is required when status is provisional")
        return self

    @model_validator(mode="after")
    def check_unique_option_names(self) -> Self:
        """Reject duplicate option names, which would make `chosen` ambiguous."""
        names = [option.name for option in self.options_considered]
        if len(names) != len(set(names)):
            raise ValueError("options_considered has duplicate names")
        return self


class Grade(Strict):
    """One importance dimension: the reason comes first so the model reasons before it grades."""

    reason: NonEmpty
    grade: Annotated[int, Field(ge=0, le=3, strict=True)]  # strict: true and "2" are not grades


class Leverage(Strict):
    """Concepts that need this one; code turns the count into a 0-3 grade."""

    idea: NonEmpty  # the concept named without its tool, e.g. "reject coercion at a trust boundary"
    dependents: list[NonEmpty]  # only concepts that cannot be learned without the idea

    @property
    def grade(self) -> int:
        # shortcut: provisional cutpoints 0 / 1 / 2-3 / 4+, refit on live batch 1's real counts
        n = len(set(self.dependents))
        return 0 if n == 0 else 1 if n == 1 else 2 if n <= 3 else 3


class Rubric(Strict):
    """Importance dimensions, each graded 0-3 against the anchors in DESIGN.md §4."""

    usage: Grade
    gap_cost: Grade
    leverage: Leverage


class Concept(Strict):
    """A concept, tradeoff or debug lesson learned during development; the input for quizzes."""

    title: NonEmpty
    kind: Literal["concept", "tradeoff", "debug"]
    explanation: Annotated[str, Field(min_length=1, max_length=600)]
    why_it_came_up: NonEmpty
    category: NonEmpty  # plain-language topic the user reviews and picks; shared across sessions
    part: Literal["fundamentals", "tools", "project"]  # what the lesson transfers to
    rubric: Rubric
    session_ids: Annotated[list[NonEmpty], Field(min_length=1)]  # a concept can recur
    sources: Annotated[list[Source], Field(min_length=1)]
    alternatives: list[Option] = Field(default_factory=list)
    misconception: NonEmpty | None = None
    tags: list[NonEmpty] = Field(default_factory=list)
    updates: Slug | None = None  # slug of the note this concept recurs in

    @property
    def importance(self) -> int:
        """Exposure times severity, 0-18: (usage + leverage) * gap_cost; see DESIGN.md §4."""
        r = self.rubric
        return (r.usage.grade + r.leverage.grade) * r.gap_cost.grade

    @property
    def signals(self) -> set[str]:
        """Where the dev was weak, from fields already extracted; feeds quiz priority."""
        found = {
            "corrected": self.misconception is not None,
            "alternative": bool(self.alternatives),
            "recurred": len(self.session_ids) > 1,
        }
        return {name for name, hit in found.items() if hit}

    @model_validator(mode="after")
    def check_refs_cite_own_sessions(self) -> Self:
        """Require every transcript ref to name one of `session_ids`.

        Catches a ref from the wrong session, not a line that does not exist.
        """
        for source in self.sources:
            session = source.ref.split(":")[0]
            if source.kind == "transcript" and session not in self.session_ids:
                raise ValueError(f"ref {source.ref!r} is not from a session in session_ids")
        return self
