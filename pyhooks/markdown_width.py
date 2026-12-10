import argparse
import re
from collections.abc import Sequence
from pathlib import Path

from pyhooks.directives import suppressed

# Link targets do not count toward width: autolinks, bare URLs, and reference-definition targets.
_AUTOLINK = re.compile(r"<[A-Za-z][A-Za-z0-9+.-]{1,31}:[^\s<>]*>|<[^\s<>@]+@[^\s<>]+>", re.ASCII)
_BARE_URL = re.compile(r"\b(?:[a-z][a-z0-9+.-]*://|www\.)[^\s<>]+", re.IGNORECASE | re.ASCII)
# Footnotes ([^1]: text) are prose, not link targets.
_REFERENCE_DEF = re.compile(r"^(\s{0,3}\[(?!\^)[^\]]+\]:)\s*\S.*$", re.ASCII)
_SENTENCE_END = ".,;:!?*_~'\""
_FENCE_MIN = 3


def _fence_run(line: str) -> str:
    for mark in "`~":
        run = len(line) - len(line.lstrip(mark))
        if run >= _FENCE_MIN:
            return line[:run]
    return ""


def _skipped(lines: Sequence[str]) -> list[bool]:
    """Mark frontmatter, fenced code, and table rows, which width does not apply to."""
    skipped = [line.lstrip(" \t").startswith("|") for line in lines]
    if lines and lines[0] == "---" and "---" in lines[1:]:
        end = lines.index("---", 1)
        skipped[: end + 1] = [True] * (end + 1)
    fence = ""
    for number, line in enumerate(lines):
        trimmed = line.lstrip(" \t")
        run = _fence_run(trimmed)
        if fence:
            skipped[number] = True
            if run[:1] == fence[:1] and len(run) >= len(fence) and not trimmed[len(run) :].strip():
                fence = ""
        elif run and not (run[0] == "`" and "`" in trimmed[len(run) :]):
            fence = run
            skipped[number] = True
    return skipped


def _destination_end(rest: str) -> int:
    """Return the index just past the ")" that closes an inline link destination, or -1."""
    if rest.startswith("<"):
        angle = rest.find(">")
        paren = rest.find(")", angle) if angle >= 0 else -1
        return paren + 1 if paren >= 0 else -1
    depth = 1
    escaped = False
    for index, char in enumerate(rest):
        if escaped:
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return index + 1
    return -1


def _url_tail(match: re.Match[str]) -> str:
    """Drop a bare URL but keep the punctuation and unbalanced ")" that end the sentence."""
    url = match[0]
    end = len(url)
    while end > 0:
        last = url[end - 1]
        if last not in _SENTENCE_END and (last != ")" or url[:end].count("(") >= url[:end].count(")")):
            break
        end -= 1
    return url[end:]


def _prose_width(line: str) -> int:
    """Count characters, keeping link text but not link targets."""
    rest = _REFERENCE_DEF.sub(r"\1", line)
    kept: list[str] = []
    while (start := rest.find("](")) >= 0:
        end = _destination_end(rest[start + 2 :])
        if end < 0:
            break
        kept.append(rest[: start + 1])
        rest = rest[start + 2 + end :]
    kept.append(rest)
    return len(_BARE_URL.sub(_url_tail, _AUTOLINK.sub("", "".join(kept))))


def main() -> int:
    parser = argparse.ArgumentParser(description="Limit Markdown prose line width")
    parser.add_argument("--max-chars", type=int, default=300)
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()
    failed = False
    for filename in args.files:
        lines = Path(filename).read_text(encoding="utf-8").splitlines()
        suppressed_lines = suppressed(lines, "markdown-width")
        skipped = _skipped(lines)
        for number, line in enumerate(lines, start=1):
            width = _prose_width(line)
            if width > args.max_chars and number not in suppressed_lines and not skipped[number - 1]:
                print(f"{filename}:{number}: {width} characters exceeds the limit of {args.max_chars}, not counting link targets, code blocks, frontmatter, or table rows. Create new lines or new sub-bullet points.")
                failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
