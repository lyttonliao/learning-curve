import pytest

from learning_curve.text import slugify


@pytest.mark.parametrize(
    ("title", "slug"),
    [
        ("Use uv", "use-uv"),
        ("  Use   uv!! ", "use-uv"),
        ("Postgres vs. MySQL: pick one", "postgres-vs-mysql-pick-one"),
        ("!!!", "untitled"),
        ("日本語", "untitled"),
        ("a" * 80, "a" * 60),
        ("a" * 59 + " b", "a" * 59),
    ],
)
def test_slugify(title: str, slug: str) -> None:
    assert slugify(title) == slug
