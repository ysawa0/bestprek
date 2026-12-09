# Cut new release

Cut new release after each atomic change. Keep `example_conf/` and `stds/` complete and current when hooks, configs, or coding standards change. Dog food new changes: enable all new lints or new configurations in this repo.
Run `make release VERSION=<version>` to update the release and example pin; CI verifies the copied setup.

# Coding standards (`stds/`)

`stds/` holds non-deterministic coding standards for `/code-review` (one file per language: `stds/PYTHON.md`, `stds/GOLANG.md`). Promote any deterministic check to a linter rule in this repo rather than adding it to `stds/`.

When setting up or upgrading `bestprek` in a consuming repository, follow [INSTALL.md](INSTALL.md) and install the matching standards file at the consuming repository root as `CODING_STANDARDS.md`:

- Python repo: copy `stds/PYTHON.md` to `CODING_STANDARDS.md`.
- Go repo: copy `stds/GOLANG.md` to `CODING_STANDARDS.md`.
- Multi-language repo: merge the matching `stds/<LANG>.md` files into a single `CODING_STANDARDS.md`.

# Testing

Testing means getting `prek run --all-files` green locally. Ignore GitHub Actions results.
