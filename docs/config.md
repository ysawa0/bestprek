# Configuration

## Example config

`example_conf/` contains:

- `prek.toml`: default hooks plus whitespace and large-file checks; add `unbold` explicitly to use it;
- `ruff.toml`: Ruff's `ALL` rule set, with boilerplate requirements and formatter conflicts excluded;
- `revive.toml`: Revive rules, required by the `revive` hook;
- `clippy.toml`: Rust cognitive-complexity and nesting limits of 15 and 3; Clippy counts Rust block nesting, so its nesting score differs from Ruff and Revive;
- `.oxfmtrc.jsonc`: JavaScript, TypeScript, and JSON formatting settings;
- `.shellcheckrc`: optional ShellCheck checks except SC2250 (variable-brace style);
- `.github/workflows/lint.yml`: the same hooks on pushes and pull requests.

`stds/` provides language coding standards (`stds/PYTHON.md`, `stds/GOLANG.md`) covering non-deterministic review rules outside linter scope; copy the matching file to `CODING_STANDARDS.md` in consuming repositories.

The Oxlint hook loads its bundled policy automatically, including all 18 custom rules. A consumer's root `.oxlintrc.json` or `.oxlintrc.jsonc` can override it. ShellCheck's SC1091 and SC2250 exclusions remain in force. Ruff retains the
hook's explicit preview-rule policy and nesting limit. See [Ruff's formatter compatibility guidance](https://docs.astral.sh/ruff/formatter/#conflicting-lint-rules) for the formatting exclusions.

Because this hook repository is public, local and CI runs do not need GitHub credentials or repository secrets to fetch it. Hooks skip languages without matching files; repositories with Go files need a root `go.mod` or `go.work`.

The Markdown hook `unbold` builds with Cargo during hook installation, so it needs a Rust toolchain. The `cargo-fmt` and `cargo-clippy` hooks also require a root `Cargo.toml` and the Clippy and rustfmt components
(`rustup component add clippy rustfmt`). They use the consuming repository’s selected toolchain and do not install one. Cargo checks the workspace’s default feature set; mutually exclusive features are not enabled together. Standard Clippy checks
cover correctness, suspicious code, complexity, style, and performance. See [Clippy usage](https://doc.rust-lang.org/clippy/usage.html) and [threshold configuration](https://doc.rust-lang.org/clippy/lint_configuration.html).

Keep `example_conf/` current whenever the hooks or their configuration change. The release command updates its revision, and CI tests the copied setup.

## Hook details

- `revive`: lint Go using `revive.toml`; the supplied config limits control-flow nesting to three levels (`max-control-nesting`) and cognitive complexity to 15. It checks redundant branches and statements, constant conditions, defer mistakes,
  value-receiver mutations, marshal receivers, unhandled errors, unchecked type assertions, deep exits, builtin/import shadowing, error/context/time/package/receiver/var naming conventions, atomic/datarace/WaitGroup bugs, and struct tags.
- `cargo-clippy`: lint all workspace packages and targets, including tests and examples; reject compiler and Clippy warnings. Reject debug macros and unfinished `todo!` / `unimplemented!` code. Enable cognitive-complexity and nesting checks, configured through `clippy.toml`.

`markdown-width` honors ESLint-style suppression comments, scoped by hook id:

```markdown
A long line <!-- bestprek-disable-line markdown-width -- generated URL -->

<!-- bestprek-disable markdown-width --> and <!-- bestprek-enable markdown-width -->
```

Directives must open an HTML comment. Separate several hook ids with commas, or omit them to suppress every hook that reads directives; put free text after ` -- `, and leave out `bestprek-enable` to suppress the rest of the file.

## Tool versions

The release tag pins each hook implementation and its tool version. Prek creates isolated Python, Node, Go, and Rust environments and prepares the required tools on first use.

The shared Ruff policy disables docstring rules (`D`, `DOC`), copyright headers (`CPY001`), print bans (`T201`), exception-message formatting (`EM`, `TRY003`), forced absolute imports (`TID252`), required `__init__.py` files (`INP001`), and
unittest-to-pytest conversion (`PT009`, `PT027`). These exclusions apply even when a consumer selects `ALL`; the hook preserves the consumer’s other ignored rules. Type annotations, correctness, security, and complexity checks remain
available. The copied `ruff.toml` enables them and includes the same exclusions for direct Ruff runs.

Project-local files such as `.oxfmtrc.jsonc` and `ruff.toml` control their respective tools. `ruff-check` always enables `SIM102`, `PLR1702` (at most three nested blocks), and curated Python correctness/style preview rules
(listed in `.pre-commit-hooks.yaml`). The `oxlint` hook extends this repository's
`.oxlintrc.json` with the consumer's root Oxlint config, allowing local overrides of the vendored [anti-slop](https://github.com/dmmulroy/anti-slop) and built-in rules. Hook arguments are passed to Oxlint.
