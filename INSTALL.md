# Install or update bestprek

Run from the consuming repository root, and run the snippets with `bash`.

1. Read the repository's `AGENTS.md`, its `prek.toml`, and any local validators first.
   - Keep intentional `exclude` and `args`.
   - Leave out a hook that duplicates or contradicts a repository validator or `AGENTS.md`, and say why in a `prek.toml` comment.
   - Run `prek run --all-files` to record failures that predate the change.

2. Clone bestprek and select its latest published release. `main` may hold an unpublished one, so use the newest tag:

   ```sh
   git clone --quiet https://github.com/ysawa0/bestprek.git tmp/bestprek
   new=$(git -C tmp/bestprek tag --sort=-v:refname | head -1)
   git -C tmp/bestprek checkout --quiet "$new"
   ```

3. New install: copy `tmp/bestprek/example_conf/prek.toml` and keep the hooks that match the repository, ignoring paths `prek.toml` excludes. `unbold` is opt-in.

   | Language | Detected by | Hooks | Copy from `example_conf/` | Standards |
   | --- | --- | --- | --- | --- |
   | All | | builtin hooks, `markdown-length`, `core-doc-size`, `markdown-width`, `markdown-links-all`, `code-length`, `directory-file-count` | `.github/workflows/lint.yml` if the repository has workflows | |
   | Python | `.py`, `.pyi`, `.ipynb`, `pyproject.toml` | `ruff-format`, `ruff-check` | | `stds/PYTHON.md` |
   | JavaScript, TypeScript | `.js`, `.jsx`, `.ts`, `.tsx`, `package.json` | `oxfmt`, `oxlint`, `oxlint-fix` | `.oxfmtrc.jsonc` | `stds/TYPESCRIPT.md` |
   | Go | root `go.mod` or `go.work` | `goimports`, `gofumpt`, `gopls-check`, `revive` | | `stds/GOLANG.md` |
   | Rust | root `Cargo.toml` | `cargo-fmt`, `cargo-clippy` | `clippy.toml` | `stds/RUST.md` |
   | Shell | `.sh`, `.bash`, `.zsh` | `shfmt`, `shellcheck` | `.shellcheckrc` | |
   | Skills | a `skills/` directory | `skill-size` | | |

4. Upgrade: set `rev` to `$new` and apply everything that changed since the old `rev`.
   - Add, rename, or drop hook ids as the diff and release notes say; a renamed hook keeps its `exclude` and `args`.
   - Add any step 3 hook the repository lacks, unless step 1 rules it out; then add the comment instead.

   ```sh
   old=<current rev>
   git -C tmp/bestprek diff "$old" "$new" -- example_conf/ stds/ .pre-commit-hooks.yaml .github/release-notes/
   ```

   Releases before 1.47 copied `ruff.toml` and `revive.toml` into repositories; bestprek now bundles both policies.
   - Delete a root copy that matches an earlier release (this snippet lists them), so the bundled policy applies.
   - Delete a customized copy too when the bundled `tmp/bestprek/pyhooks/ruff.toml` or `tmp/bestprek/revive.toml` already covers its changes; run the hook without it to confirm.
   - Keep a `ruff.toml` that nested Ruff configs `extend`. A kept copy no longer gets policy updates, so merge in changes from the bundled file.

   ```sh
   git -C tmp/bestprek log --format=%h -- example_conf/ruff.toml example_conf/revive.toml | while read -r c; do
     for f in ruff.toml revive.toml; do git -C tmp/bestprek show "${c}:example_conf/${f}" 2>/dev/null | cmp -s - "$f" && echo "unmodified $f"; done
   done | sort -u
   ```

5. Install `CODING_STANDARDS.md` at the repository root only; a nested project uses the root's.
   - With one language, copy its `stds/` file verbatim.
   - With several, use this layout with sections in the order Python, Go, TypeScript, Rust. Drop each file's `# ` title and `Apply every rule below` line, and demote its `##` headings to `###`:

   ```markdown
   # Coding Standards

   Apply every rule for each modified language during `/code-review`.

   ## Python

   ### Hard
   ...
   ```

   On upgrade, apply the `stds/` diff and keep repository-specific rules.

6. Mark new files with `git add -N`, since `prek run --all-files` checks only tracked files. Run it and fix new findings within scope. If a hook contradicts the repository's `AGENTS.md` or its own validator, stop and ask before rewriting content in bulk.

7. Delete `tmp/bestprek`, review the diff, and commit according to the repository's instructions. Report the release, changed files, deliberate differences from `example_conf/`, and the validation result.
