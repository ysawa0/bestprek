# bestprek

Pre-commit hooks

## Hooks

- `oxfmt`: format JavaScript, JSX, TypeScript, TSX, and JSON
- `oxlint`: lint JavaScript, JSX, TypeScript, and TSX with the bundled anti-slop policy
- `oxlint-fix`: apply the `oxlint` policy's autofixes; manual stage, run with `prek run oxlint-fix --all-files`
- `ruff-check`: lint Python and Jupyter files with the bundled ruff policy, or the repository's own Ruff config
- `ruff-format`: format Python and Jupyter files with the same config
- `unbold`: strip Markdown bold markers in place while preserving code and escaped punctuation
- `markdown-width`: reject Markdown prose lines over 300 characters, not counting link targets, URLs, code blocks, frontmatter, or table rows; configure with `--max-chars`
- `markdown-length`: reject Markdown files over 20 KB, roughly 5k tokens; configure with `--max-kb`
- `core-doc-size`: reject `AGENTS.md` and `CLAUDE.md` over 3 KB, and `README.md` over 4 KB; configure with `--max-agents-kb` and `--max-readme-kb`
- `skill-size`: reject `SKILL.md` over 4 KB and other Markdown in a `skills/` directory over 12 KB; configure with `--max-kb` and `--max-ref-kb`
- `markdown-links`: check that local Markdown link and image targets exist
- `markdown-links-all`: run `markdown-links` on every tracked Markdown file on each commit, so deleting or renaming a linked file fails; skip paths with `--exclude REGEX`, since top-level and hook `exclude` patterns do not apply
- `code-length`: reject code files over 1,000 lines; configure with `--max-lines`
- `directory-file-count`: reject subdirectories with more than 20 tracked files; configure with `--max-files`
- `gofumpt`: format Go
- `goimports`: format Go and fix imports
- `gopls-check`: run `gopls check` on Go files
- `revive`: lint Go with the bundled revive policy, including nesting and cognitive-complexity limits
- `cargo-fmt`: format every Rust package in the current Cargo workspace
- `cargo-clippy`: lint the Cargo workspace with Clippy and reject warnings, debug macros, and unfinished code
- `shellcheck`: lint shell scripts
- `shfmt`: format shell scripts

## Setup

Install Prek with `brew install prek`, then have an agent follow [INSTALL.md](INSTALL.md) to install or upgrade bestprek in a repository.

See [docs/config.md](docs/config.md) for the example files, hook details, and tool requirements, and [docs/development.md](docs/development.md) to work on this repository.
