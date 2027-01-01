import argparse
import importlib
import pkgutil
import re
from pathlib import Path

import pytest

import learning_curve

SKILL = Path(__file__).parent.parent / "skills" / "learning-curve" / "SKILL.md"


class _Parsed(Exception):
    def __init__(self, parser: argparse.ArgumentParser) -> None:
        self.parser = parser


def entry_points(monkeypatch: pytest.MonkeyPatch) -> set[str]:
    """Return every `module` or `module subcommand` a user can run, read from the parsers."""

    def capture(self: argparse.ArgumentParser, *_: object, **__: object) -> None:
        raise _Parsed(self)

    monkeypatch.setattr(argparse.ArgumentParser, "parse_args", capture)
    names = set()
    for info in pkgutil.iter_modules(learning_curve.__path__):
        module = importlib.import_module(f"learning_curve.{info.name}")
        if not hasattr(module, "main"):
            continue
        with pytest.raises(_Parsed) as parsed:
            module.main([])
        subs = [
            a for a in parsed.value.parser._actions if isinstance(a, argparse._SubParsersAction)
        ]
        choices = subs[0].choices if subs else {}
        names |= {f"{info.name} {c}" for c in choices} or {info.name}
    return names


def test_skill_lists_every_entry_point(monkeypatch: pytest.MonkeyPatch) -> None:
    match = re.search(r"Here there are (\d+): (.+?)\.\s", SKILL.read_text(encoding="utf-8"))
    assert match, "SKILL.md lost its entry-point list"
    listed = set(re.findall(r"`([^`]+)`", match[2]))
    assert listed == entry_points(monkeypatch) | {"pytest"}
    assert int(match[1]) == len(listed)
