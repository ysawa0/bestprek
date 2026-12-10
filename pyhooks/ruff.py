from __future__ import annotations

import re
import subprocess
import sys
import tomllib
from functools import cache
from pathlib import Path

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


@cache
def _has_config(directory: Path) -> bool:
    if (directory / "ruff.toml").is_file() or (directory / ".ruff.toml").is_file():
        return True
    pyproject = directory / "pyproject.toml"
    return pyproject.is_file() and "ruff" in tomllib.loads(pyproject.read_text(encoding="utf-8")).get("tool", {})


def _configured(path: Path, root: Path) -> bool:
    """Report whether a Ruff config in the file's directory or an ancestor up to root governs it."""
    for directory in path.resolve().parents:
        if _has_config(directory):
            return True
        if directory == root:
            return False
    return False


def _ruff_args(arguments: list[str], cwd: Path, *, bundled: bool) -> list[str]:
    extra: list[str] = []
    if bundled:
        extra.append(f"--config={BUNDLED_CONFIG}")
        target = None if _has_target_version(arguments) else _infer_target_version(cwd)
        if target is not None:
            extra.append(f"--target-version={target}")
    if arguments and arguments[0] == "check":
        extra.append("--extend-per-file-ignores=" + ",".join(f"*:{rule}" for rule in IGNORED_RULES))
    return [arguments[0], *extra, *arguments[1:]] if arguments else extra


def main() -> int:
    arguments = sys.argv[1:]
    cwd = Path.cwd().resolve()
    if _has_explicit_config(arguments):
        return subprocess.run(["ruff", *_ruff_args(arguments, cwd, bundled=False)], check=False).returncode
    # A config file passed with --config disables Ruff's per-directory discovery, so run files under a Ruff config
    # natively and pass the bundled policy only for files that no config governs.
    files = [arg for arg in arguments[1:] if not arg.startswith("-") and Path(arg).is_file()]
    if not files:
        groups = [(arguments, not _has_config(cwd))]
    else:
        options = [arg for arg in arguments if arg not in files]
        native = [f for f in files if _configured(Path(f), cwd)]
        bare = [f for f in files if f not in native]
        groups = [(options + group, bundled) for group, bundled in ((native, False), (bare, True)) if group]
    status = 0
    for args, bundled in groups:
        # Ruff's runtime scales with the files prek passes, so no timeout is set.
        status = max(status, subprocess.run(["ruff", *_ruff_args(args, cwd, bundled=bundled)], check=False).returncode)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
