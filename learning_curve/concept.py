"""Write validated concepts as Markdown notes in `docs/concepts/`."""

import json
from pathlib import Path

from learning_curve.adr import slugify, yaml_str
from learning_curve.models import Concept, Source


def render_concept(concept: Concept) -> str:
    """Render `concept` as a Markdown note with YAML frontmatter."""
    front = [
        "---",
        f"title: {yaml_str(concept.title)}",
        f"kind: {yaml_str(concept.kind)}",
        f"importance: {concept.importance}",
        f"rubric: {json.dumps(concept.rubric.model_dump(), ensure_ascii=False)}",
        f"session_ids: [{', '.join(yaml_str(s) for s in concept.session_ids)}]",
        f"sources: {json.dumps([s.model_dump() for s in concept.sources])}",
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


def read_front(note: str) -> tuple[list[str], list[Source]]:
    """Return `session_ids` and `sources` from a note rendered by `render_concept`."""
    lines = note.split("---\n")[1].splitlines()
    front = {key: value for key, _, value in (line.partition(": ") for line in lines)}
    sources = [Source.model_validate(s) for s in json.loads(front["sources"])]
    return json.loads(front["session_ids"]), sources


def write_concept(concept: Concept, root: Path) -> Path:
    """Write `concept` to `<root>/docs/concepts/<slug>.md` and return the path.

    A new concept never overwrites a note. A concept with `updates` rewrites that note,
    keeping its `session_ids` and `sources`.

    Raises:
        FileExistsError: a new concept's slug is taken.
        FileNotFoundError: `updates` names no note.
        ValueError: the update would drop the note's misconception or alternatives.
    """
    directory = root / "docs" / "concepts"
    directory.mkdir(parents=True, exist_ok=True)
    if concept.updates is None:
        path = directory / f"{slugify(concept.title)}.md"
        with path.open("x", encoding="utf-8") as f:
            f.write(render_concept(concept))
        return path
    path = directory / f"{concept.updates}.md"
    old = path.read_text(encoding="utf-8")
    for section, kept in (
        ("## Misconception", concept.misconception),
        ("## Alternatives", concept.alternatives),
    ):
        if f"\n{section}\n" in old and not kept:
            raise ValueError(f"update to {concept.updates!r} would drop its {section[3:]}")
    sessions, sources = read_front(old)
    merged = concept.model_copy(
        update={
            "session_ids": [*sessions, *(s for s in concept.session_ids if s not in sessions)],
            "sources": [*sources, *(s for s in concept.sources if s not in sources)],
        }
    )
    path.write_text(render_concept(merged), encoding="utf-8")
    return path
