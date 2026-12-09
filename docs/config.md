# Configuration

## Example config and bundled policies

`example_conf/` contains only the files consuming repositories may copy:

- `prek.toml`: default hooks plus whitespace and large-file checks; add `unbold` explicitly to use it;
- `clippy.toml`: Rust cognitive-complexity and nesting limits of 15 and 3; Clippy counts Rust block nesting, so its nesting score differs from Ruff and Revive;
- `.oxfmtrc.jsonc`: JavaScript, TypeScript, and JSON formatting settings;
- `.shellcheckrc`: optional ShellCheck checks except SC2250 (variable-brace style);
- `.github/workflows/lint.yml`: the same hooks on pushes and pull requests.

`ruff`, `revive`, and `oxlint` bundle their default policies inside `bestprek` so `rev` bumps propagate updates automatically:

- **`ruff-check` / `ruff-format` (`ys-ruff`)**: bundles `pyhooks/ruff.toml` (`ALL` rule set, `line-length = 300`, `max-nested-blocks = 3`, double quotes). If a consumer defines `ruff.toml`, `.ruff.toml`, or `[tool.ruff]` in `pyproject.toml`, `ys-ruff`
  extends the bundled policy with it (unless `extend` or `--config` is already set).
- **`revive` (`ys-revive`)**: embeds root `revive.toml` and uses it whenever the consumer has no local `revive.toml` (and no `-config` flag).
- **`oxlint` (`ys-oxlint`)**: loads bundled `.oxlintrc.json` (including all 18 custom `anti-slop` rules) and extends it with any consumer `.oxlintrc.json` or `.oxlintrc.jsonc`.

`stds/` provides language coding standards (`PYTHON.md`, `GOLANG.md`, `TYPESCRIPT.md`, `RUST.md`) for non-deterministic `/code-review` rules; `bestprek-sync` copies or merges the matching files to `CODING_STANDARDS.md`.

Because this hook repository is public, local and CI runs do not need GitHub credentials or repository secrets to fetch it. Hooks skip languages without matching files; repositories with Go files need a root `go.mod` or `go.work`.

The Markdown hook `unbold` builds with Cargo during hook installation, so it needs a Rust toolchain. The `cargo-fmt` and `cargo-clippy` hooks also require a root `Cargo.toml` and the Clippy and rustfmt components
(`rustup component add clippy rustfmt`). They use the consuming repository’s selected toolchain and do not install one. Standard Clippy checks cover correctness, suspicious code, complexity, style, and performance. See
[Clippy usage](https://doc.rust-lang.org/clippy/usage.html) and [threshold configuration](https://doc.rust-lang.org/clippy/lint_configuration.html).

Keep `example_conf/` and `stds/` current whenever hooks or policies change. The release command updates the revision, and CI tests both the copied example and `bestprek-sync`.

## Hook details

- `revive`: enforces `max-control-nesting` (3), `cognitive-complexity` (15), redundant branches/statements, defer mistakes, value-receiver and marshal-receiver checks, `unhandled-error` (allowlisting `fmt.Print*`/`fmt.Fprint*`,
  `strings.Builder.Write*`, and `bytes.Buffer.Write*`), unchecked type assertions, deep exits, builtin/import shadowing, error/context/time/naming conventions, atomic/datarace/WaitGroup bugs, and struct tags.
- `cargo-clippy`: lints all workspace packages and targets with `-D warnings`, rejecting debug macros, `todo!`/`unimplemented!`, undocumented `unsafe` blocks, `mem::forget`, and cognitive-complexity/nesting limits via `clippy.toml`.

`markdown-width` honors ESLint-style suppression comments, scoped by hook id:

```markdown
A long line <!-- bestprek-disable-line markdown-width -- generated URL -->

<!-- bestprek-disable markdown-width --> and <!-- bestprek-enable markdown-width -->
```

Directives must open an HTML comment. Separate several hook ids with commas, or omit them to suppress every hook that reads directives; put free text after ` -- `, and leave out `bestprek-enable` to suppress the rest of the file.

## Tool versions

The release tag pins each hook implementation and its tool version. Prek creates isolated Python, Node, Go, and Rust environments and prepares the required tools on first use.

The shared Ruff policy disables docstring rules (`D`, `DOC`), copyright headers (`CPY001`), print bans (`T201`), exception-message formatting (`EM`, `TRY003`), forced absolute imports (`TID252`), required `__init__.py` files (`INP001`),
unittest-to-pytest conversion (`PT009`, `PT027`), safe subprocess list/path checks (`S603`, `S606`, `S607`), and formatter conflicts. These exclusions apply even when a consumer selects `ALL` or overrides `ignore`.
Ruff uses the bundled policy only when the repository root has no `ruff.toml`, `.ruff.toml`, or `pyproject.toml` `[tool.ruff]`; otherwise it uses the repository's own configs, including nested ones. `ruff-check` also enables
`SIM102`, `PLR1702` (max 3 nested blocks), and the curated preview rules listed in `.pre-commit-hooks.yaml`.
