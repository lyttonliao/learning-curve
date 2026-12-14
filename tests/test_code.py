import subprocess
from pathlib import Path

from learning_curve.cli import code_context


def commit_file(root: Path, name: str, text: str) -> str:
    """Commit `text` as `name` in a fresh repo at `root`; return the commit SHA."""
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run([*git, "init", "-q"], check=True)
    (root / name).parent.mkdir(parents=True, exist_ok=True)
    (root / name).write_text(text)
    subprocess.run([*git, "add", name], check=True)
    subprocess.run([*git, "-c", "commit.gpgsign=false", "commit", "-qm", "seed"], check=True)
    out = subprocess.run([*git, "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
    return out.stdout.strip()


def test_code_context_counts_lines_at_commit(tmp_path: Path) -> None:
    sha = commit_file(tmp_path, "d/a.py", "1\n2\n3\n")
    line_count = code_context(tmp_path)["line_count"]
    assert line_count(sha, "d/a.py") == 3
    assert line_count(sha, "missing.py") is None
    assert line_count(sha, "d") is None  # a tree, not a blob
