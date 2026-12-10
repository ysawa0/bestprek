#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
mkdir -p tmp

cargo +stable build --release --locked
prek validate-config prek.toml
prek validate-manifest .pre-commit-hooks.yaml
prek run --all-files
# Check against the project environment so hook dependencies such as markdown-it-py resolve.
uv run --locked --with ty ty check pyhooks scripts .ci
uv run --no-sync python3 .ci/hook_checks.py
uv run --no-sync python3 .ci/example_checks.py
uv run --no-sync python3 .ci/release_checks.py
uv run --no-sync python3 .ci/sync_checks.py
