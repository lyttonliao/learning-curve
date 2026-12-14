"""Digest of a repo at one commit: the file tree, then line-numbered files the model picks."""

import subprocess
from pathlib import Path


def blob_lines(root: Path, sha: str, path: str) -> list[bytes] | None:
    """Return the lines of `path` at commit `sha` in `root`, or None if no such file.

    The single source of line numbers for both the digest and the code-ref check.
    """
    # cat-file blob, not show: show prints a directory listing for a tree and exits 0
    blob = subprocess.run(
        ["git", "-C", str(root), "cat-file", "blob", f"{sha}:{path}"],
        capture_output=True,
        check=False,
    )
    return blob.stdout.splitlines() if blob.returncode == 0 else None
