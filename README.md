# bestprek

Pre-commit hooks

## Hooks

- `oxfmt`: format JavaScript, JSX, TypeScript, TSX, and JSON
- `oxlint`: lint JavaScript, JSX, TypeScript, and TSX with the bundled anti-slop policy
- `oxlint-fix`: apply the `oxlint` policy's autofixes; manual stage, run with `prek run oxlint-fix --all-files`
- `ruff-check`: lint Python and Jupyter files
- `ruff-format`: format Python and Jupyter files
- `unbold`: strip Markdown bold markers in place while preserving code and escaped punctuation
- `markdown-width`: reject Markdown prose lines over 300 characters, skipping table rows; configure with `--max-chars`
- `markdown-length`: reject Markdown files over 20 KB, roughly 5k tokens; configure with `--max-kb`
- `core-doc-size`: reject `AGENTS.md` and `CLAUDE.md` over 3 KB, and `README.md` and `SKILL.md` over 4 KB; configure with `--max-agents-kb`, `--max-readme-kb`, and `--max-skill-kb`
- `skill-length`: reject Markdown other than `SKILL.md` in a `skills/` directory over 12 KB; configure with `--max-ref-kb`
- `markdown-links`: check that local Markdown link and image targets exist
- `code-length`: reject code files over 1,000 lines; configure with `--max-lines`
- `directory-file-count`: reject subdirectories with more than 20 tracked files; configure with `--max-files`
- `gofumpt`: format Go
- `goimports`: format Go and fix imports
- `gopls-check`: run `gopls check` on Go files
- `revive`: lint Go using `revive.toml`, including nesting and cognitive-complexity limits
- `cargo-fmt`: format every Rust package in the current Cargo workspace
- `cargo-clippy`: lint the Cargo workspace with Clippy and reject warnings, debug macros, and unfinished code
- `shellcheck`: lint shell scripts
- `shfmt`: format shell scripts

## Setup

Agents installing or upgrading a consuming repository should follow [INSTALL.md](INSTALL.md).

Install Prek with `brew install prek`, copy `example_conf/` (including hidden files) into the repository root, keep the hooks you need, then run:

```sh
cp -R /path/to/bestprek/example_conf/. /path/to/your-repo/
cd /path/to/your-repo
prek install --prepare-hooks
prek run --all-files
```

See [docs/config.md](docs/config.md) for the example files, hook details, and tool requirements, and [docs/development.md](docs/development.md) to work on this repository.
