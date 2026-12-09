import argparse
import math
from pathlib import Path


def parse(description: str, flag: str, default: int) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(flag, type=int, default=default)
    parser.add_argument("files", nargs="+")
    return parser.parse_args()


def code() -> int:
    args = parse("Limit code file length", "--max-lines", 1000)
    failed = False
    for filename in args.files:
        with Path(filename).open("rb") as file:
            lines = sum(1 for _ in file)
        if lines > args.max_lines:
            print(
                f"{filename}: {lines} lines exceeds the limit of {args.max_lines}. "
                "Split or refactor the code file as needed."
            )
            failed = True
    return int(failed)


def too_big(filename: str, max_kb: int, why: str, fix: str) -> bool:
    size = Path(filename).stat().st_size
    if size <= max_kb * 1024:
        return False
    tokens = max_kb * 256
    estimate = f"{tokens // 1000}k" if tokens >= 1000 else str(tokens)
    print(
        f"{filename}: {math.ceil(size / 1024)} KB, over the "
        f"{max_kb} KB limit (~{estimate} tokens).\n  Why: {why}\n  Fix: {fix}"
    )
    return True


def markdown() -> int:
    args = parse("Limit Markdown file size", "--max-kb", 20)
    why = (
        "agents load whole Markdown files into context, so large files waste tokens "
        "and bury the parts that matter."
    )
    fix = (
        "split it into focused files, delete what is outdated or unneeded, or move "
        "history into an archive/ directory and add it to this hook's exclude in prek.toml."
    )
    failed = [too_big(f, args.max_kb, why, fix) for f in args.files]
    return int(any(failed))


def skill() -> int:
    args = parse("Limit agent skill reference size", "--max-ref-kb", 12)
    why = "an agent loads a whole reference file each time it follows a link to it."
    fix = (
        "split it into references that each cover one task, link each from SKILL.md, "
        "and delete what is outdated or unneeded."
    )
    failed = [
        too_big(f, args.max_ref_kb, why, fix)
        for f in args.files
        if Path(f).name != "SKILL.md"
    ]
    return int(any(failed))


def core_doc() -> int:
    parser = argparse.ArgumentParser(
        description="Limit AGENTS.md, README.md and SKILL.md size"
    )
    parser.add_argument("--max-agents-kb", type=int, default=3)
    parser.add_argument("--max-readme-kb", type=int, default=4)
    parser.add_argument("--max-skill-kb", type=int, default=4)
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()
    limits = {
        "AGENTS.md": (
            args.max_agents_kb,
            "agents load it into context at the start of every session.",
            (
                "keep the rules every task needs, move detail into docs it links to, "
                "and delete what is outdated or unneeded."
            ),
        ),
        "README.md": (
            args.max_readme_kb,
            "readers and agents open it first to get oriented.",
            (
                "keep a high-level overview, move detail into docs it links to, "
                "and delete what is outdated or unneeded."
            ),
        ),
        "SKILL.md": (
            args.max_skill_kb,
            "an agent loads the whole SKILL.md every time the skill triggers.",
            (
                "keep SKILL.md to when and how to use the skill, split detail into files "
                "in a references/ directory beside it, link each from SKILL.md, and "
                "delete what is outdated or unneeded."
            ),
        ),
    }
    limits["CLAUDE.md"] = limits["AGENTS.md"]
    failed = [too_big(f, *limits[Path(f).name]) for f in args.files]
    return int(any(failed))
