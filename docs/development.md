# Development

CI checks, test suites, and fixtures live in `.ci/`. Run the same checks as GitHub Actions with:

```sh
.ci/check.sh
```

The GitHub workflow in `.github/workflows/ci.yml` prepares the tools and calls this script. The repository's `prek.toml` runs this worktree's published hooks through `prek try-repo`, including uncommitted changes. To run only the end-to-end hook suite:

```sh
uv run --no-sync python3 .ci/hook_checks.py
```

The Rust `unbold` tool lives under `prose/`; the Go `ys-gopls-check` wrapper lives under `ys-gopls-check/`. Hook test cases live under `.ci/fixtures/`; see [its README](../.ci/fixtures/README.md).

The end-to-end suite installs hooks from the committed HEAD in a temporary consuming repository. It checks lint failures, formatter output, ignored files, code preservation, and clean second runs. Commit implementation changes before running it.

See [AGENTS.md](../AGENTS.md) for the release steps.
