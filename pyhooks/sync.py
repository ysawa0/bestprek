from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

REPOSITORY_URL = "https://github.com/ysawa0/bestprek"
RETIRED_HOOKS = frozenset({"unslop-prose"})
# Renamed hooks keep their block, including exclude and args.
RENAMED_HOOKS = {"skill-length": "skill-size"}
RETIRED_FILES = (".unslop.json",)
SKIP_DIRS = frozenset(
    {
        ".git",
        ".venv",
        "venv",
        "node_modules",
        "target",
        "dist",
        "tmp",
        ".ruff_cache",
        ".pytest_cache",
        "vendor",
    }
)
CORE_HOOKS = frozenset(
    {
        "markdown-length",
        "core-doc-size",
        "markdown-width",
        "markdown-links",
        "code-length",
        "directory-file-count",
    }
)
LANGUAGE_HOOKS: dict[str, tuple[str, ...]] = {
    "skills": ("skill-size",),
    "python": ("ruff-format", "ruff-check"),
    "js": ("oxfmt", "oxlint", "oxlint-fix"),
    "go": ("goimports", "gofumpt", "gopls-check", "revive"),
    "shell": ("shfmt", "shellcheck"),
    "rust": ("cargo-fmt", "cargo-clippy"),
}
LANGUAGE_CONFIGS: dict[str, tuple[str, ...]] = {
    "js": (".oxfmtrc.jsonc",),
    "rust": ("clippy.toml",),
    "shell": (".shellcheckrc",),
}
LANGUAGE_STDS: tuple[tuple[str, str, str], ...] = (
    ("python", "Python", "PYTHON.md"),
    ("go", "Go", "GOLANG.md"),
    ("js", "TypeScript", "TYPESCRIPT.md"),
    ("rust", "Rust", "RUST.md"),
)

_HOOK_ID_RE = re.compile(r'(?m)^id\s*=\s*"([^"]+)"')
_REPO_URL_RE = re.compile(r'(?m)^repo\s*=\s*"([^"]+)"')
_REV_RE = re.compile(r'(?m)^(rev\s*=\s*")[^"]+(")')


def _list_repo_files(target: Path) -> list[Path]:
    if (target / ".git").exists():
        result = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=target,
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode == 0:
            return [Path(line) for line in result.stdout.splitlines() if line]
    return [path.relative_to(target) for path in target.rglob("*") if path.is_file() and not (SKIP_DIRS & set(path.relative_to(target).parts))]


def detect_languages(target: Path) -> set[str]:
    files = _list_repo_files(target)
    languages: set[str] = set()
    if (target / "go.mod").is_file() or (target / "go.work").is_file():
        languages.add("go")
    if (target / "Cargo.toml").is_file():
        languages.add("rust")
    for rel in files:
        if "skills" in rel.parts[:-1]:
            languages.add("skills")
        suffix = rel.suffix.lower()
        name = rel.name
        if name in {"pyproject.toml", "setup.py"} or suffix in {".py", ".pyi", ".ipynb"}:
            languages.add("python")
        elif name == "package.json" or suffix in {".js", ".jsx", ".ts", ".tsx"}:
            languages.add("js")
        elif suffix in {".sh", ".bash", ".zsh"}:
            languages.add("shell")
    return languages


def _desired_hooks(languages: set[str]) -> set[str]:
    hooks = set(CORE_HOOKS)
    for lang in languages:
        hooks.update(LANGUAGE_HOOKS.get(lang, ()))
    return hooks


def _split_repo_sections(text: str) -> list[str]:
    parts = re.split(r"(?m)(?=^\[\[repos\]\]\s*$)", text)
    return [part for part in parts if part.strip()]


def _split_hook_blocks(section: str) -> tuple[str, list[str]]:
    parts = re.split(r"(?m)(?=^\[\[repos\.hooks\]\]\s*$)", section)
    return parts[0], parts[1:]


def _hook_id(block: str) -> str | None:
    match = _HOOK_ID_RE.search(block)
    return match.group(1) if match else None


def _index_hook_blocks(hook_blocks: list[str]) -> dict[str, str]:
    blocks: dict[str, str] = {}
    for block in hook_blocks:
        hid = _hook_id(block)
        if hid is not None:
            blocks[hid] = block.rstrip()
    return blocks


def _example_hook_blocks(example_text: str) -> tuple[str, str, dict[str, str]]:
    builtin = ""
    bestprek_header = ""
    blocks: dict[str, str] = {}
    for section in _split_repo_sections(example_text):
        match = _REPO_URL_RE.search(section)
        repo = match.group(1) if match else ""
        if repo == "builtin":
            builtin = section.rstrip()
        elif repo == REPOSITORY_URL:
            header, hook_blocks = _split_hook_blocks(section)
            bestprek_header = header.rstrip()
            blocks = _index_hook_blocks(hook_blocks)
    return builtin, bestprek_header, blocks


def _render_fresh_prek(example_text: str, version: str, desired: set[str]) -> str:
    builtin, header, blocks = _example_hook_blocks(example_text)
    pinned_header = _REV_RE.sub(rf"\g<1>{version}\g<2>", header, count=1)
    selected = [block for hid, block in blocks.items() if hid in desired]
    chunks = [builtin, pinned_header, *selected]
    return "\n\n".join(chunks) + "\n"


def _upgrade_prek(existing_text: str, example_text: str, version: str, desired: set[str]) -> str:
    _, _, example_blocks = _example_hook_blocks(example_text)
    sections = _split_repo_sections(existing_text)
    out_sections: list[str] = []
    for section in sections:
        match = _REPO_URL_RE.search(section)
        if not match or match.group(1) != REPOSITORY_URL:
            out_sections.append(section.rstrip())
            continue
        header, hook_blocks = _split_hook_blocks(section)
        updated_header = _REV_RE.sub(rf"\g<1>{version}\g<2>", header.rstrip(), count=1)
        kept: list[str] = []
        present: set[str] = set()
        for original in hook_blocks:
            hid = _hook_id(original)
            if hid in RETIRED_HOOKS:
                continue
            block = original
            if hid in RENAMED_HOOKS:
                hid = RENAMED_HOOKS[hid]
                block = _HOOK_ID_RE.sub(f'id = "{hid}"', original, count=1)
            if hid is not None:
                present.add(hid)
            kept.append(block.rstrip())
        added = [block for hid, block in example_blocks.items() if hid in desired and hid not in present]
        out_sections.append("\n\n".join([updated_header, *kept, *added]))
    return "\n\n".join(out_sections) + "\n"


def _demote_headings(markdown: str) -> str:
    lines = markdown.splitlines()
    body = [line for line in lines if not line.startswith("# ") and not line.startswith("Apply every rule below")]
    trimmed = "\n".join(body).strip()
    return re.sub(r"(?m)^## ", "### ", trimmed)


def _render_standards(source: Path, languages: set[str]) -> str | None:
    chosen = [(label, source / "stds" / filename) for lang, label, filename in LANGUAGE_STDS if lang in languages and (source / "stds" / filename).is_file()]
    if not chosen:
        return None
    if len(chosen) == 1:
        return chosen[0][1].read_text(encoding="utf-8")
    sections = [
        "# Coding Standards",
        "Apply every rule for each modified language during `/code-review`.",
    ]
    for label, path in chosen:
        sections.append(f"## {label}\n\n{_demote_headings(path.read_text(encoding='utf-8'))}")
    return "\n\n".join(sections) + "\n"


def _sync_configs(source: Path, target: Path, languages: set[str], *, with_ci: bool, force: bool) -> list[str]:
    copied: list[str] = []
    rel_paths: list[str] = []
    for lang in sorted(languages):
        rel_paths.extend(LANGUAGE_CONFIGS.get(lang, ()))
    if with_ci or (target / ".github" / "workflows").is_dir():
        rel_paths.append(".github/workflows/lint.yml")
    for rel in rel_paths:
        src = source / "example_conf" / rel
        dst = target / rel
        if not src.is_file() or (dst.exists() and not force):
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        copied.append(rel)
    return copied


def _sync_standards(source: Path, target: Path, languages: set[str], *, update_stds: bool) -> str:
    rendered = _render_standards(source, languages)
    if rendered is None:
        return "skipped (no matching language stds)"
    dst = target / "CODING_STANDARDS.md"
    if not dst.exists() or update_stds:
        dst.write_text(rendered, encoding="utf-8")
        return "updated CODING_STANDARDS.md"
    if dst.read_text(encoding="utf-8") == rendered:
        return "CODING_STANDARDS.md up to date"
    return "kept existing CODING_STANDARDS.md (pass --update-stds to overwrite)"


def _resolve_version(source: Path | None, requested: str | None) -> str:
    if requested:
        return requested
    if source is not None:
        return (source / "RELEASE").read_text(encoding="utf-8").splitlines()[0].strip()
    return subprocess.check_output(
        ["gh", "release", "view", "--repo", "ysawa0/bestprek", "--json", "tagName", "--jq", ".tagName"],
        text=True,
    ).strip()


@dataclass(slots=True, frozen=True)
class SyncOptions:
    with_ci: bool = False
    force: bool = False
    update_stds: bool = False
    install: bool = True


def sync_repo(source: Path, target: Path, version: str, options: SyncOptions) -> None:
    languages = detect_languages(target)
    desired = _desired_hooks(languages)
    example_text = (source / "example_conf" / "prek.toml").read_text(encoding="utf-8")
    prek_path = target / "prek.toml"
    if prek_path.is_file():
        updated = _upgrade_prek(prek_path.read_text(encoding="utf-8"), example_text, version, desired)
        mode = "upgraded"
    else:
        updated = _render_fresh_prek(example_text, version, desired)
        mode = "created"
    prek_path.write_text(updated, encoding="utf-8")

    removed: list[str] = []
    for filename in RETIRED_FILES:
        retired = target / filename
        if retired.is_file():
            retired.unlink()
            removed.append(filename)

    copied = _sync_configs(source, target, languages, with_ci=options.with_ci, force=options.force)
    stds_status = _sync_standards(source, target, languages, update_stds=options.update_stds)

    if options.install:
        subprocess.run(["prek", "validate-config", "prek.toml"], cwd=target, check=True)
        subprocess.run(["prek", "install", "--prepare-hooks"], cwd=target, check=True)

    print(f"bestprek {version}: {mode} prek.toml (languages: {', '.join(sorted(languages)) or 'none'})")
    if copied:
        print(f"copied configs: {', '.join(copied)}")
    if removed:
        print(f"removed retired files: {', '.join(removed)}")
    print(f"standards: {stds_status}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Install or upgrade bestprek configuration and coding standards.")
    parser.add_argument("--target", type=Path, default=Path(), help="Consuming repository root (default: cwd)")
    parser.add_argument("--source", type=Path, help="Local bestprek checkout (skips cloning from GitHub)")
    parser.add_argument("--version", help="Specific bestprek release tag (default: latest GitHub release)")
    parser.add_argument("--with-ci", action="store_true", help="Copy .github/workflows/lint.yml if missing")
    parser.add_argument("--force", action="store_true", help="Overwrite existing non-bundled tool configs")
    parser.add_argument("--update-stds", action="store_true", help="Overwrite existing CODING_STANDARDS.md")
    parser.add_argument("--no-install", action="store_true", help="Skip running prek validate-config and install")
    args = parser.parse_args()

    target = args.target.resolve()
    options = SyncOptions(with_ci=args.with_ci, force=args.force, update_stds=args.update_stds, install=not args.no_install)
    if args.source is not None:
        source = args.source.resolve()
        version = _resolve_version(source, args.version)
        sync_repo(source, target, version, options)
        return

    version = _resolve_version(None, args.version)
    with tempfile.TemporaryDirectory(prefix="bestprek-sync-") as tmp:
        source = Path(tmp) / "bestprek"
        subprocess.run(
            ["git", "clone", "--depth", "1", "--branch", version, f"{REPOSITORY_URL}.git", str(source)],
            check=True,
        )
        sync_repo(source, target, version, options)


if __name__ == "__main__":
    main()
