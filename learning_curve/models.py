"""Pydantic models for Claude's JSON output: the trust boundary before anything is written."""

import datetime as dt
import re
from typing import Annotated, Literal, Self, get_args

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, model_validator


class Strict(BaseModel):
    """Base model: unknown keys are errors and strings are trimmed."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


NonEmpty = Annotated[str, Field(min_length=1)]
Slug = Annotated[str, Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")]
Status = (
    Literal["provisional", "accepted"] | Annotated[str, Field(pattern=r"^superseded-by-\d{4}$")]
)

# Full-match patterns per source kind. Line-range kinds name groups `start` and `end` (or None).
_SHAS = re.compile(r"[0-9a-fA-F]{4,40}(?:\s+[0-9a-fA-F]{4,40})*")
_REF_PATTERNS: dict[str, re.Pattern[str]] = {
    "transcript": re.compile(r"[\w-]+:L(?P<start>\d+)(?:-(?P<end>\d+))?"),
    # shortcut: no colons or newlines in paths; upgrade if this repo ever has one.
    "code": re.compile(r"[0-9a-fA-F]{7,40}:[^:\n]+:L(?P<start>[1-9]\d*)(?:-(?P<end>\d+))?"),
    "pr": re.compile(r"#\d+|https?://\S+"),
    "commit": _SHAS,
    "inferred": _SHAS,
    "doc": re.compile(r"https?://[^\s#]+#\S+"),  # the fragment names the cited section
}


class Option(Strict):
    """An alternative that was weighed."""

    name: NonEmpty
    summary: NonEmpty


class Source(Strict):
    """Evidence for a record.

    `ref` format depends on `kind`: `<session_id>:L<n>[-<m>]` for a transcript,
    `<sha>:<path>:L<n>[-<m>]` for code, `#42` or a URL for a pull request, one or more commit
    SHAs for a commit or when inferred from history, a URL with a `#section` for a doc.
    """

    kind: Literal["transcript", "code", "pr", "commit", "inferred", "doc"]
    ref: NonEmpty
    # when a doc was read: pages change after they are cited; left out of dumps when unset
    accessed: dt.date | None = Field(default=None, exclude_if=lambda v: v is None)

    @model_validator(mode="after")
    def check_ref_matches_kind(self) -> Self:
        """Reject a `ref` that does not fit its `kind`, or a reversed line range."""
        match = _REF_PATTERNS[self.kind].fullmatch(self.ref)
        if not match:
            raise ValueError(f"ref {self.ref!r} is not a valid {self.kind} ref")
        end = match.groupdict().get("end")  # {} for kinds without line ranges
        if end and int(end) < int(match["start"]):
            raise ValueError(f"ref {self.ref!r} has its line range reversed")
        return self

    @model_validator(mode="after")
    def check_ref_is_entry_marker(self, info: ValidationInfo) -> Self:
        """Require both ends of a transcript ref to be entry markers in that session's digest.

        Reads `context={"markers": {session_id: set[int]}}`. Skipped without a context, so every
        CLI that loads a transcript ref must pass one.
        """
        markers = (info.context or {}).get("markers")
        if markers is None or self.kind != "transcript":
            return self
        session, lines = self.ref.split(":L")  # safe: check_ref_matches_kind already ran
        valid = markers.get(session, set())
        for n in lines.split("-"):
            if int(n) not in valid:
                raise ValueError(f"ref {self.ref!r}: L{n} is not an entry in the digest")
        return self

    @model_validator(mode="after")
    def check_code_ref_exists(self, info: ValidationInfo) -> Self:
        """Require a code ref's file to exist at its commit, with its line range inside the file.

        Reads `context={"line_count": Callable[[sha, path], int | None]}`, None meaning no such
        file at that commit. Skipped without it, so every CLI that loads a code ref must pass one.
        """
        line_count = (info.context or {}).get("line_count")
        if line_count is None or self.kind != "code":
            return self
        sha, path, lines = self.ref.split(":")  # safe: check_ref_matches_kind already ran
        count = line_count(sha, path)
        if count is None:
            raise ValueError(f"ref {self.ref!r}: {path} does not exist at {sha}")
        if int(lines[1:].split("-")[-1]) > count:  # last line cited: the end, or the only line
            raise ValueError(f"ref {self.ref!r}: {path} has only {count} lines at {sha}")
        return self

    @model_validator(mode="after")
    def check_accessed_only_for_doc(self) -> Self:
        """Require `accessed` on a doc source, and only there."""
        if (self.kind == "doc") != (self.accessed is not None):
            raise ValueError("accessed is required for a doc source, and only for one")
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
    """One graded dimension: the reason comes first so the model reasons before it grades."""

    reason: NonEmpty
    grade: Annotated[int, Field(ge=0, le=3, strict=True)]  # strict: true and "2" are not grades


class Level(Grade):
    """Who already knows the concept: 0 beginner, 1 mid, 2 senior; senior is the top."""

    grade: Annotated[int, Field(ge=0, le=2, strict=True)]


class Rubric(Strict):
    """Graded dimensions 0-3, level 0-2, anchored in DESIGN.md §4; level is not in importance."""

    usage: Grade
    gap_cost: Grade
    centrality: Grade  # graded per category, side by side; at most two 3s per category
    level: Level

    @property
    def importance(self) -> int:
        """Exposure times severity, 0-18: (usage + centrality) * gap_cost; see DESIGN.md §4."""
        return (self.usage.grade + self.centrality.grade) * self.gap_cost.grade


Part = Literal["fundamentals", "tools", "project"]
PARTS: tuple[Part, ...] = get_args(Part)  # course order


class Concept(Strict):
    """A concept, tradeoff or debug lesson learned during development; the input for quizzes."""

    title: NonEmpty
    kind: Literal["concept", "tradeoff", "debug"]
    explanation: Annotated[str, Field(min_length=1, max_length=600)]
    why_it_came_up: NonEmpty
    category: NonEmpty  # plain-language topic the user reviews and picks; shared across sessions
    part: Part  # what the lesson transfers to
    rubric: Rubric
    session_ids: list[NonEmpty] = Field(default_factory=list)  # empty for code-only notes
    sources: Annotated[list[Source], Field(min_length=1)]
    misconception: NonEmpty | None = None
    tags: list[NonEmpty] = Field(default_factory=list)
    updates: Slug | None = None  # slug of the note this concept recurs in
    replace_code: bool = False  # drift: the update's code refs are all the code the note keeps

    @property
    def signals(self) -> set[str]:
        """Where the dev was weak, from fields already extracted; feeds quiz priority."""
        found = {
            "corrected": self.misconception is not None,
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


class Answer(Strict):
    """One graded quiz answer as the `/quiz` skill stages it; `quiz record` adds date and commit."""

    notes: Annotated[list[Slug], Field(min_length=1)]  # pass means every listed note is shown
    question: NonEmpty
    answer: NonEmpty
    reason: NonEmpty  # before the verdict, so the grader reasons first
    verdict: Literal["pass", "partial", "fail"]


class AnswerRecord(Answer):
    """One line of `.course/quiz.jsonl`: an answer plus when and at which commit it was graded."""

    date: dt.date
    commit: Annotated[str, Field(pattern=r"^[0-9a-f]{40}$")]
