# Install or update bestprek

Run from the consuming repository root.

1. Run `bestprek-sync` to install or upgrade `prek.toml`, non-bundled tool configs (`.oxfmtrc.jsonc`, `clippy.toml`, `.shellcheckrc`), and `CODING_STANDARDS.md` (from `stds/PYTHON.md`, `stds/GOLANG.md`, `stds/TYPESCRIPT.md`, `stds/RUST.md`):

   ```sh
   uvx --from git+https://github.com/ysawa0/bestprek bestprek-sync
   ```

   Pass `--with-ci` to add `.github/workflows/lint.yml`, `--update-stds` to refresh an existing `CODING_STANDARDS.md`, or `--version <tag>` to pin a specific release. `ruff`, `revive`, and `oxlint` load bestprek's bundled policies automatically and
   use repo-local configs instead when present (`ruff.toml`, `.ruff.toml`, `[tool.ruff]`, `revive.toml`); `oxlint` extends its policy with `.oxlintrc.json`.

   Sync adds every hook that matches the repository's languages. To keep one out, add `# bestprek-sync: skip <hook-id>, ...` to `prek.toml`.

2. Run every configured hook and fix issues within scope. If a hook contradicts the repository's `AGENTS.md` or its own validator, stop and ask before rewriting content in bulk:

   ```sh
   prek run --all-files
   ```

3. Review the diff and commit according to the consuming repository's instructions. Report the installed release, updated files, and validation result.
