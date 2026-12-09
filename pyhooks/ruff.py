from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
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
_TOOL_RUFF_HEADER_RE = re.compile(r"(?m)^(\[tool\.ruff\]\s*)$")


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


def _find_local_config(cwd: Path) -> tuple[Path, bool] | None:
    for name in ("ruff.toml", ".ruff.toml"):
        candidate = cwd / name
        if candidate.is_file():
            return candidate, False
    pyproject = cwd / "pyproject.toml"
    if pyproject.is_file():
        data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        if "ruff" in data.get("tool", {}):
            return pyproject, True
    return None


def _merge_config(local: Path, *, is_pyproject: bool, temp_dir: Path) -> tuple[Path | None, bool]:
    text = local.read_text(encoding="utf-8")
    data = tomllib.loads(text)
    section = data.get("tool", {}).get("ruff", {}) if is_pyproject else data
    has_target = isinstance(section, dict) and "target-version" in section
    if isinstance(section, dict) and "extend" in section:
        return None, has_target
    extend_line = f"extend = {json.dumps(str(BUNDLED_CONFIG))}"
    if is_pyproject:
        merged = _TOOL_RUFF_HEADER_RE.sub(rf"\1{extend_line}\n", text, count=1) if _TOOL_RUFF_HEADER_RE.search(text) else f"{text.rstrip()}\n\n[tool.ruff]\n{extend_line}\n"
        out = temp_dir / "pyproject.toml"
    else:
        merged = f"{extend_line}\n{text}"
        out = temp_dir / "ruff.toml"
    out.write_text(merged, encoding="utf-8")
    return out, has_target


def _insert_extra_flags(arguments: list[str], cwd: Path, config_path: Path | None, *, has_local_target: bool = False) -> list[str]:
    extra: list[str] = []
    if config_path is not None:
        extra.append(f"--config={config_path}")
    if not has_local_target and not _has_target_version(arguments) and config_path is not None and config_path.name != "pyproject.toml":
        target = _infer_target_version(cwd)
        if target is not None:
            extra.append(f"--target-version={target}")
    if arguments and arguments[0] == "check":
        extra.append("--extend-per-file-ignores=" + ",".join(f"*:{rule}" for rule in IGNORED_RULES))
    return [arguments[0], *extra, *arguments[1:]] if arguments else extra


def main() -> NoReturn:
    arguments = sys.argv[1:]
    cwd = Path.cwd()
    if _has_explicit_config(arguments):
        final_args = _insert_extra_flags(arguments, cwd, None)
        os.execvp("ruff", ["ruff", *final_args])

    local = _find_local_config(cwd)
    if local is None:
        final_args = _insert_extra_flags(arguments, cwd, BUNDLED_CONFIG)
        os.execvp("ruff", ["ruff", *final_args])

    local_path, is_pyproject = local
    with tempfile.TemporaryDirectory(prefix="bestprek-ruff-") as tmp:
        merged, has_target = _merge_config(local_path, is_pyproject=is_pyproject, temp_dir=Path(tmp))
        final_args = _insert_extra_flags(arguments, cwd, merged, has_local_target=has_target)
        result = subprocess.run(["ruff", *final_args], check=False)
        raise SystemExit(result.returncode)
