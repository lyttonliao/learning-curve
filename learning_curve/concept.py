"""Write validated concepts as Markdown notes in `docs/concepts/`."""

import json
from pathlib import Path

from learning_curve.models import Concept, Rubric, Source
from learning_curve.text import slugify, yaml_str


def render_concept(concept: Concept) -> str:
    """Render `concept` as a Markdown note with YAML frontmatter."""
    front = [
        "---",
        f"title: {yaml_str(concept.title)}",
        f"kind: {yaml_str(concept.kind)}",
        f"category: {yaml_str(concept.category)}",
        f"part: {yaml_str(concept.part)}",
        f"importance: {concept.rubric.importance}",
        f"rubric: {json.dumps(concept.rubric.model_dump(), ensure_ascii=False)}",
        f"session_ids: [{', '.join(yaml_str(s) for s in concept.session_ids)}]",
        f"sources: {json.dumps([s.model_dump(mode='json') for s in concept.sources])}",
        f"tags: [{', '.join(yaml_str(t) for t in concept.tags)}]",
        "---",
    ]
    body = [
        f"# {concept.title}",
        "",
        "## Explanation",
        "",
        concept.explanation,
        "",
        "## Why it came up",
        "",
        concept.why_it_came_up,
        "",
    ]
    if concept.misconception:
        body += ["## Misconception", "", concept.misconception, ""]
    if concept.alternatives:
        options = [f"- **{o.name}**: {o.summary}" for o in concept.alternatives]
        body += ["## Alternatives", "", *options, ""]
    return "\n".join([*front, "", *body])


def read_front(note: str) -> tuple[list[str], list[Source], str, str, Rubric]:
    """Return `session_ids`, `sources`, `category`, `part`, and `rubric` from
    a note rendered by `render_concept`. Raises `ValueError` if the note has no front matter or
    a front-matter key is missing, `ValidationError` if the rubric lacks `level`."""
    parts = note.split("---\n")
    if len(parts) < 3:  # opening and closing `---`
        raise ValueError("note has no front matter between `---` lines")
    lines = parts[1].splitlines()
    # every value was written as JSON by render_concept, so json.loads parses it; no YAML parser
    front = {key: value for key, _, value in (line.partition(": ") for line in lines)}
    missing = {"session_ids", "sources", "rubric", "category", "part"} - front.keys()
    if missing:
        raise ValueError(f"front matter lacks {', '.join(sorted(missing))}")
    sources = [Source.model_validate(s) for s in json.loads(front["sources"])]
    rubric = Rubric.model_validate(json.loads(front["rubric"]))
    return (
        json.loads(front["session_ids"]),
        sources,
        json.loads(front["category"]),
        json.loads(front["part"]),
        rubric,
    )


def _headings(note: str) -> set[str]:
    """Return the `## ` heading lines of `note` outside fenced code blocks."""
    headings, fenced = set(), False
    for line in note.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith("## "):
            headings.add(line)
    return headings


def plan_concept(concept: Concept, root: Path) -> tuple[Path, str]:
    """Return the path and text `write_concept` would write; writes nothing.

    Raises:
        FileExistsError: a new concept's slug is taken.
        FileNotFoundError: `updates` names no note.
        ValueError: the update would drop the note's misconception or alternatives, or change
            its category or part.
    """
    directory = root / "docs" / "concepts"
    if concept.updates is None:
        path = directory / f"{slugify(concept.title)}.md"
        if path.exists():
            raise FileExistsError(f"{path} already exists")
        return path, render_concept(concept)
    path = directory / f"{concept.updates}.md"
    old = path.read_text(encoding="utf-8")
    sessions, sources, category, part, _ = read_front(old)
    for field, new, stored in (
        ("category", concept.category, category),
        ("part", concept.part, part),
    ):
        if new != stored:
            msg = f"update to {concept.updates!r} would move its {field} {stored!r} to "
            raise ValueError(f"{msg}{new!r}; reuse {stored!r}")
    headings = _headings(old)
    for section, kept in (
        ("## Misconception", concept.misconception),
        ("## Alternatives", concept.alternatives),
    ):
        if section in headings and not kept:
            raise ValueError(f"update to {concept.updates!r} would drop its {section[3:]}")
    merged = concept.model_copy(
        update={
            # list, not set: keeps citation order, old refs first
            "session_ids": [*sessions, *(s for s in concept.session_ids if s not in sessions)],
            "sources": [*sources, *(s for s in concept.sources if s not in sources)],
        }
    )
    return path, render_concept(merged)


def write_concept(concept: Concept, root: Path) -> Path:
    """Write `concept` to `<root>/docs/concepts/<slug>.md` and return the path.

    A new concept never overwrites a note. A concept with `updates` rewrites the note, keeping
    its `session_ids` and `sources`. Every other field, rubric included, comes from the new
    concept. Raises as `plan_concept` does.
    """
    path, text = plan_concept(concept, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x" if concept.updates is None else "w", encoding="utf-8") as f:
        f.write(text)
    return path
