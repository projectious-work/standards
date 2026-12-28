#!/bin/sh
# The local gate. Every change passes it before a merge.
set -eu
cd "$(dirname "$0")/.."

while read -r program version; do # .tool-versions pins what no lockfile does
  have=$("$program" --version 2>/dev/null | grep -Eo '[0-9]+(\.[0-9]+)+' | head -n 1 || true)
  case "$have." in
    "$version".*) ;;
    *) echo "error: $program $version is needed, found: ${have:-none}" >&2 && exit 1 ;;
  esac
done <.tool-versions

files=$(git ls-files -co --exclude-standard -- '*.py' ':!.standards' ':!.agents' ':!.claude')
test -n "$files" || { echo "error: no Python file to check" >&2 && exit 1; }

uv lock --check
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy --strict .
uv run --locked pytest
