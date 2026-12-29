#!/bin/sh
# The local gate. Every change passes it before a merge.
# With `lint` or `tests`, only this part runs and ends with the number of what it checked; scripts/check calls it so.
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

part=${1:-all}
case $part in
  all | lint | tests) ;;
  *) echo "error: expected lint, tests, or nothing" >&2 && exit 2 ;;
esac
if [ "$part" != tests ]; then
  uv lock --check
  uv run --locked ruff format --check .
  uv run --locked ruff check .
  uv run --locked mypy --strict .
  echo "checked: $(echo "$files" | wc -l)"
fi
if [ "$part" != lint ]; then
  out=$(uv run --locked pytest 2>&1) || { printf '%s\n' "$out" && exit 1; }
  printf '%s\n' "$out"
  echo "checked: $(printf '%s\n' "$out" | sed -n 's/^\(.*[^0-9]\)\{0,1\}\([0-9][0-9]*\) passed.*/\2/p')"
fi
