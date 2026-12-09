from __future__ import annotations

import os
import re
import sys
import tomllib
from pathlib import Path
from typing import NoReturn

# Keep these off even when a consuming repository selects ALL or overrides ignore.
IGNORED_RULES = (
    "D",
    "DOC",
    "CPY001",
    "T201",
    "EM",
    "TRY003",
    "TID252",
    "INP001",
    "PT009",
    "PT027",
    "S603",
    "S606",
    "S607",
    "COM812",
    "COM819",
    "E111",
    "E114",
    "E117",
    "ISC002",
    "Q000",
    "Q001",
    "Q002",
    "Q003",
    "Q004",
    "W191",
)

BUNDLED_CONFIG = Path(__file__).resolve().with_name("ruff.toml")
_REQUIRES_PYTHON_RE = re.compile(r"3\.(\d+)")


def _has_explicit_config(arguments: list[str]) -> bool:
    for idx, arg in enumerate(arguments):
        if arg == "--isolated":
            return True
        if arg == "--config" and idx + 1 < len(arguments) and "=" not in arguments[idx + 1]:
            return True
        if arg.startswith("--config=") and "=" not in arg.removeprefix("--config="):
            return True
    return False


def _has_target_version(arguments: list[str]) -> bool:
    return any(arg == "--target-version" or arg.startswith("--target-version=") for arg in arguments)


def _infer_target_version(cwd: Path) -> str | None:
    pyproject = cwd / "pyproject.toml"
    if not pyproject.is_file():
        return None
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    requires = data.get("project", {}).get("requires-python")
    if not isinstance(requires, str):
        return None
    match = _REQUIRES_PYTHON_RE.search(requires)
    return f"py3{match.group(1)}" if match else None


def _has_local_config(cwd: Path) -> bool:
    if (cwd / "ruff.toml").is_file() or (cwd / ".ruff.toml").is_file():
        return True
    pyproject = cwd / "pyproject.toml"
    return pyproject.is_file() and "ruff" in tomllib.loads(pyproject.read_text(encoding="utf-8")).get("tool", {})


def _ruff_args(arguments: list[str], cwd: Path) -> list[str]:
    extra: list[str] = []
    # A config file passed with --config disables ruff's per-directory discovery, so the bundled policy applies only to repositories without their own root config.
    if not _has_explicit_config(arguments) and not _has_local_config(cwd):
        extra.append(f"--config={BUNDLED_CONFIG}")
        target = None if _has_target_version(arguments) else _infer_target_version(cwd)
        if target is not None:
            extra.append(f"--target-version={target}")
    if arguments and arguments[0] == "check":
        extra.append("--extend-per-file-ignores=" + ",".join(f"*:{rule}" for rule in IGNORED_RULES))
    return [arguments[0], *extra, *arguments[1:]] if arguments else extra


def main() -> NoReturn:
    os.execvp("ruff", ["ruff", *_ruff_args(sys.argv[1:], Path.cwd())])
