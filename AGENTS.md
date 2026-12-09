# Cut new release

Cut new release after each atomic change. Keep `example_conf/` and `stds/` complete and current when hooks, configs, or coding standards change. Dog food new changes: enable all new lints or new configurations in this repo.

1. Update the local repository to the latest `main`.
2. Update the repository's configs and `example_conf/` for the latest hook and tool versions.
3. Write `.github/release-notes/<version>.md`.
4. Run `make release VERSION=<version>` to update `RELEASE` and `example_conf/prek.toml`; check every config references the new release.
5. Commit and push to `main`. CI runs the checks, then creates the GitHub release and tag; it is the sole publisher.

# Coding standards (`stds/`)

`stds/` holds non-deterministic coding standards for `/code-review` (one file per language: `stds/PYTHON.md`, `stds/GOLANG.md`). Promote any deterministic check to a linter rule in this repo rather than adding it to `stds/`.

When setting up or upgrading `bestprek` in a consuming repository, follow [INSTALL.md](INSTALL.md) and install the matching standards file at the consuming repository root as `CODING_STANDARDS.md`:

- Python repo: copy `stds/PYTHON.md` to `CODING_STANDARDS.md`.
- Go repo: copy `stds/GOLANG.md` to `CODING_STANDARDS.md`.
- Multi-language repo: merge the matching `stds/<LANG>.md` files into a single `CODING_STANDARDS.md`.

# Testing

Testing means getting `prek run --all-files` green locally. Ignore GitHub Actions results.
