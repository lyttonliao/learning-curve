"""Where the plugin keeps its per-reader state inside a project: one folder, all gitignored."""

from pathlib import Path

COURSE_DIR = Path(".lc-course")
DOCS_DIR = COURSE_DIR / "docs"  # course, concepts and decisions: the site's docs_dir
