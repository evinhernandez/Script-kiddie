from __future__ import annotations

import re
from pathlib import Path

import yaml
from pathspec import PathSpec

from .models import Rule

DEFAULT_EXCLUDE_GLOBS = [
    ".git/**",
    "**/.git/**",
    ".hg/**",
    "**/.hg/**",
    ".svn/**",
    "**/.svn/**",
    ".next/**",
    "**/.next/**",
    "node_modules/**",
    "**/node_modules/**",
    ".venv/**",
    "**/.venv/**",
    "venv/**",
    "**/venv/**",
    "__pycache__/**",
    "**/__pycache__/**",
    ".mypy_cache/**",
    "**/.mypy_cache/**",
    ".pytest_cache/**",
    "**/.pytest_cache/**",
    "rulesets/**",
    "**/rulesets/**",
    "policies/**",
    "**/policies/**",
    "infra/**",
    "**/infra/**",
    "tests/**",
    "**/tests/**",
    "test_*.py",
    "**/test_*.py",
    "*.test.js",
    "**/*.test.js",
    "*.test.ts",
    "**/*.test.ts",
]


def load_ruleset(path: str | Path) -> list[Rule]:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return [Rule(**r) for r in data.get("rules", [])]


def _spec(globs: list[str]) -> PathSpec:
    return PathSpec.from_lines("gitignore", globs)


def iter_files(root: Path, include: list[str], exclude: list[str]) -> list[Path]:
    inc = _spec(include or ["**/*"])
    combined_excludes = [*DEFAULT_EXCLUDE_GLOBS, *(exclude or [])]
    exc = _spec(combined_excludes)
    out: list[Path] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if not inc.match_file(rel):
            continue
        if exc.match_file(rel):
            continue
        out.append(p)
    return out


def compile_patterns(rule: Rule) -> list[re.Pattern[str]]:
    compiled = []
    for p in rule.patterns:
        try:
            compiled.append(re.compile(p, flags=re.IGNORECASE | re.MULTILINE))
        except re.error as e:
            raise ValueError(f"Invalid regex in rule {rule.id}: {p!r} — {e}") from e
    return compiled
