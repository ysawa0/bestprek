"""Exercise bestprek-sync across fresh installs, multi-language merges, and upgrades."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "RELEASE").read_text(encoding="utf-8").splitlines()[0].strip()


def _run_sync(target: Path, *extra: str) -> str:
    result = subprocess.run(
        [sys.executable, "-m", "pyhooks.sync", "--source", str(ROOT), "--target", str(target), "--no-install", *extra],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=True,
    )
    return result.stdout


def _hook_ids(prek_toml: Path) -> list[str]:
    data = tomllib.loads(prek_toml.read_text(encoding="utf-8"))
    bundle = next(repo for repo in data["repos"] if repo["repo"] == "https://github.com/ysawa0/bestprek")
    if bundle["rev"] != VERSION:
        raise AssertionError(f"expected rev {VERSION}, got {bundle['rev']}")
    return [hook["id"] for hook in bundle["hooks"]]


def _test_fresh_python(base: Path) -> None:
    repo = base / "py-repo"
    repo.mkdir()
    (repo / "pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")
    _run_sync(repo)
    ids = _hook_ids(repo / "prek.toml")
    if "ruff-check" not in ids or "revive" in ids or "oxlint" in ids:
        raise AssertionError(f"unexpected hooks for Python repo: {ids}")
    if (repo / "ruff.toml").exists():
        raise AssertionError("bundled ruff.toml should not be copied")
    if (repo / "CODING_STANDARDS.md").read_text(encoding="utf-8") != (ROOT / "stds" / "PYTHON.md").read_text(encoding="utf-8"):
        raise AssertionError("Python CODING_STANDARDS.md mismatch")


def _test_fresh_multi_language(base: Path) -> None:
    repo = base / "multi-repo"
    repo.mkdir()
    (repo / "go.mod").write_text("module demo\n\ngo 1.26\n", encoding="utf-8")
    (repo / "package.json").write_text('{"name": "demo"}\n', encoding="utf-8")
    (repo / "Cargo.toml").write_text('[package]\nname = "demo"\nversion = "0.1.0"\n', encoding="utf-8")
    (repo / "build.sh").write_text("#!/usr/bin/env bash\necho ok\n", encoding="utf-8")
    _run_sync(repo, "--with-ci")
    ids = _hook_ids(repo / "prek.toml")
    for expected in ("revive", "oxlint", "cargo-clippy", "shellcheck", "core-doc-size"):
        if expected not in ids:
            raise AssertionError(f"missing {expected} in {ids}")
    for copied in (".oxfmtrc.jsonc", "clippy.toml", ".shellcheckrc", ".github/workflows/lint.yml"):
        if not (repo / copied).is_file():
            raise AssertionError(f"missing copied config {copied}")
    if (repo / "revive.toml").exists():
        raise AssertionError("bundled revive.toml should not be copied")
    stds = (repo / "CODING_STANDARDS.md").read_text(encoding="utf-8")
    for heading in ("## Go", "## TypeScript", "## Rust"):
        if heading not in stds:
            raise AssertionError(f"missing {heading} in merged CODING_STANDARDS.md")


def _test_upgrade_preserves_local_and_prunes_retired(base: Path) -> None:
    repo = base / "upgrade-repo"
    repo.mkdir()
    (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
    (repo / ".unslop.json").write_text("{}\n", encoding="utf-8")
    (repo / "CODING_STANDARDS.md").write_text("# Custom\n", encoding="utf-8")
    (repo / "prek.toml").write_text(
        (
            '[[repos]]\nrepo = "https://github.com/ysawa0/bestprek"\nrev = "1.40"\n\n[[repos.hooks]]\nid = "unslop-prose"\n\n[[repos.hooks]]\nid = "ruff-check"\n\n'
            '[[repos.hooks]]\nid = "skill-length"\nexclude = "^skills/notes\\\\.md$"\n\n'
            '[[repos]]\nrepo = "local"\n\n[[repos.hooks]]\nid = "custom-check"\nname = "custom"\nentry = "true"\nlanguage = "system"\n'
        ),
        encoding="utf-8",
    )
    _run_sync(repo)
    ids = _hook_ids(repo / "prek.toml")
    if "unslop-prose" in ids or "core-doc-size" not in ids or "ruff-format" not in ids:
        raise AssertionError(f"unexpected upgraded hooks: {ids}")
    if (repo / ".unslop.json").exists():
        raise AssertionError(".unslop.json should be removed")
    if "skill-length" in ids or ids.count("skill-size") != 1 or 'id = "skill-size"\nexclude = "^skills/notes\\\\.md$"' not in (repo / "prek.toml").read_text(encoding="utf-8"):
        raise AssertionError(f"skill-length must be renamed to skill-size with its exclude kept: {ids}")
    if "custom-check" not in (repo / "prek.toml").read_text(encoding="utf-8"):
        raise AssertionError("local hooks must be preserved on upgrade")
    if (repo / "CODING_STANDARDS.md").read_text(encoding="utf-8") != "# Custom\n":
        raise AssertionError("existing CODING_STANDARDS.md should not be overwritten without --update-stds")


# example_conf/ruff.toml as released in 1.43, which sync removes from consuming repositories.
LEGACY_RUFF = """line-length = 300

[lint]
select = ["ALL"]
# Skip boilerplate requirements and leave formatting to ruff-format.
# https://docs.astral.sh/ruff/formatter/#conflicting-lint-rules
ignore = [
  "D", "DOC", "CPY001", "T201", "EM", "TRY003",
  "TID252", "INP001", "PT009", "PT027",
  "COM812", "COM819",
  "E111", "E114", "E117", "ISC002",
  "Q000", "Q001", "Q002", "Q003", "Q004", "W191",
]

[lint.pylint]
max-nested-blocks = 3

[format]
quote-style = "double"
indent-style = "space"
docstring-code-format = true
"""


def _test_skip_legacy_and_nested(base: Path) -> None:
    repo = base / "skip-repo"
    nested = repo / "pkg"
    nested.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
    (repo / "README.md").write_text("# Demo\n", encoding="utf-8")
    (repo / "ruff.toml").write_text(LEGACY_RUFF, encoding="utf-8")
    (repo / "revive.toml").write_text("# customized\n", encoding="utf-8")
    (repo / "prek.toml").write_text(
        '# bestprek-sync: skip markdown-width, code-length\n[[repos]]\nrepo = "https://github.com/ysawa0/bestprek"\nrev = "1.40"\n\n[[repos.hooks]]\nid = "ruff-check"\n',
        encoding="utf-8",
    )
    _run_sync(repo)
    ids = _hook_ids(repo / "prek.toml")
    if "markdown-width" in ids or "code-length" in ids or "markdown-length" not in ids:
        raise AssertionError(f"skip comment not honored: {ids}")
    if (repo / "ruff.toml").exists() or not (repo / "revive.toml").exists():
        raise AssertionError("only unmodified legacy configs should be removed")
    kept = base / "kept-repo"
    (kept / "sub").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(kept)], check=True)
    (kept / "ruff.toml").write_text(LEGACY_RUFF, encoding="utf-8")
    (kept / "sub" / "ruff.toml").write_text('extend = "../ruff.toml"\n', encoding="utf-8")
    (kept / "sub" / "app.py").write_text("x = 1\n", encoding="utf-8")
    _run_sync(kept)
    if not (kept / "ruff.toml").exists():
        raise AssertionError("a legacy ruff.toml that nested configs may extend must be kept")
    (nested / "main.py").write_text("y = 2\n", encoding="utf-8")
    _run_sync(nested)
    if (nested / "CODING_STANDARDS.md").exists():
        raise AssertionError("nested projects must not get their own CODING_STANDARDS.md")


def main() -> None:
    (ROOT / "tmp").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sync-", dir=ROOT / "tmp") as directory:
        base = Path(directory)
        # Make base its own repository so nested-project detection never sees this checkout.
        subprocess.run(["git", "init", "-q", str(base)], check=True)
        _test_fresh_python(base)
        _test_fresh_multi_language(base)
        _test_upgrade_preserves_local_and_prunes_retired(base)
        _test_skip_legacy_and_nested(base)
    print("PASS sync: fresh Python, multi-language merge, upgrade preservation, skips, legacy configs, and nested projects")


if __name__ == "__main__":
    main()
