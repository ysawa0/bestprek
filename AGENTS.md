# Cut new release

Cut new release after each atomic change. Keep `example_conf/` and `stds/` complete and current when hooks, configs, or coding standards change. Dog food new changes: enable all new lints or new configurations in this repo.

1. Update the local repository to the latest `main`.
2. Update the repository's configs and `example_conf/` for the latest hook and tool versions.
3. Write `.github/release-notes/<version>.md`.
4. Canary the change on one real consuming repository before releasing: `prek try-repo <this checkout> <hook-id> --all-files`, or for `INSTALL.md` changes, a fresh agent following it in a scratch clone. Review the diff.
5. Run `make release VERSION=<version>` to update `RELEASE` and `example_conf/prek.toml`; check every config references the new release.
6. Commit and push to `main`. CI runs the checks, then creates the GitHub release and tag; it is the sole publisher.

# Coding standards (`stds/`)

`stds/` holds non-deterministic coding standards for `/code-review` (`PYTHON.md`, `GOLANG.md`, `TYPESCRIPT.md`, `RUST.md`). Promote deterministic checks to linter rules rather than adding them to `stds/`.

When setting up or upgrading `bestprek` in a consuming repository, follow [INSTALL.md](INSTALL.md) so the matching `stds/<LANG>.md` is installed as `CODING_STANDARDS.md` at the repository root (merged for multi-language repos).

# Testing

Testing means getting `prek run --all-files` green locally. Ignore GitHub Actions results.
