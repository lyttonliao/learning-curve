"""Write validated concepts as Markdown notes in `.lc-course/docs/concepts/`."""

import json
from pathlib import Path

from learning_curve.models import Concept, Rubric, Source
from learning_curve.paths import DOCS_DIR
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


def _section(note: str, heading: str) -> str | None:
    """Return the text under `heading` in `note`, or None; headings in code blocks don't count."""
    body: list[str] | None = None
    fenced = False
    for line in note.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith("## "):
            if body is not None:
                break
            body = [] if line == heading else None
            continue
        if body is not None:
            body.append(line)
    if body is None:
        return None
    return "\n".join(body).strip() or None


def plan_concept(concept: Concept, root: Path) -> tuple[Path, str]:
    """Return the path and text `write_concept` would write; writes nothing.

    Raises:
        FileExistsError: a new concept's slug is taken.
        FileNotFoundError: `updates` names no note.
        ValueError: the update would change the note's category or part.
    """
    directory = root / DOCS_DIR / "concepts"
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
    if concept.replace_code:  # drift: the update brings all the code evidence the note keeps
        sources = [s for s in sources if s.kind != "code"]
    else:
        # harvest: an old ref into a re-cited file would report drift forever, while refs into
        # files the update does not cite are still the note's only evidence for them
        recited = {s.ref.split(":")[1] for s in concept.sources if s.kind == "code"}
        sources = [s for s in sources if s.kind != "code" or s.ref.split(":")[1] not in recited]
    merged = concept.model_copy(
        update={
            # a misconception is evidence of a gap; an update that omits it keeps the old one
            "misconception": concept.misconception or _section(old, "## Misconception"),
            # list, not set: keeps citation order, old refs first
            "session_ids": [*sessions, *(s for s in concept.session_ids if s not in sessions)],
            "sources": [*sources, *(s for s in concept.sources if s not in sources)],
        }
    )
    return path, render_concept(merged)


def write_concept(concept: Concept, root: Path) -> Path:
    """Write `concept` to `<root>/.lc-course/docs/concepts/<slug>.md` and return the path.

    A new concept never overwrites a note. A concept with `updates` rewrites the note, keeping its
    `session_ids`, its `sources` (old code refs only into files the update does not re-cite, none
    with `replace_code`) and its misconception unless the update brings one. Every other field,
    rubric included, comes from the new concept. Raises as `plan_concept` does.
    """
    path, text = plan_concept(concept, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x" if concept.updates is None else "w", encoding="utf-8") as f:
        f.write(text)
    return path
