import argparse
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt


def check_file(source: Path, parser: MarkdownIt) -> bool:
    failed = False
    for block in parser.parse(source.read_text(encoding="utf-8")):
        for token in block.children or []:
            attribute = {"link_open": "href", "image": "src"}.get(token.type)
            if attribute is None or not isinstance(destination := token.attrGet(attribute), str):
                continue
            url = urlsplit(destination)
            if url.scheme or url.netloc or not url.path:
                continue
            path = unquote(url.path)
            target = Path.cwd() / path.lstrip("/") if path.startswith("/") else source.parent / path
            if not target.exists():
                print(f"{source}: local link target not found: {destination}")
                failed = True
    return failed


def tracked_markdown(exclude: re.Pattern[str] | None) -> list[str]:
    result = subprocess.run(["git", "ls-files", "-z", "--", "*.md", "*.markdown"], capture_output=True, check=True)
    names = [os.fsdecode(name) for name in result.stdout.split(b"\0") if name]
    return [name for name in names if Path(name).is_file() and not (exclude and exclude.search(name))]


def main() -> int:
    parser = argparse.ArgumentParser(description="Check local Markdown link and image targets")
    parser.add_argument("--all", action="store_true", help="check every tracked Markdown file instead of the given files")
    parser.add_argument("--exclude", type=re.compile, help="with --all, skip paths matching this regex")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args()
    filenames = tracked_markdown(args.exclude) if args.all else args.files
    markdown = MarkdownIt("commonmark")
    results = [check_file(Path(filename), markdown) for filename in filenames]
    return int(any(results))
