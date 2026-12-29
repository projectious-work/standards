#!/bin/sh
# The local gate. Every change passes it before a merge.
# With `lint` or `tests`, only this part runs and ends with the number of what it checked; scripts/check calls it so.
# package.json and pnpm-lock.yaml pin the version of every program.
set -eu
cd "$(dirname "$0")/.."

files=$(git ls-files -co --exclude-standard -- '*.ts' '*.js' ':!.standards' ':!.agents' ':!.claude')
test -n "$files" || { echo "error: no TypeScript or JavaScript file to check" >&2 && exit 1; }

part=${1:-all}
case $part in
  all | lint | tests) ;;
  *) echo "error: expected lint, tests, or nothing" >&2 && exit 2 ;;
esac
if [ "$part" != tests ]; then
  pnpm exec prettier --check .
  pnpm exec eslint .
  pnpm exec tsc --noEmit
  echo "checked: $(echo "$files" | wc -l)"
fi
if [ "$part" != lint ]; then
  # Vitest prints colours even here, except for an agent; the line below could not read the number then.
  out=$(NO_COLOR=1 pnpm exec vitest run 2>&1) || { printf '%s\n' "$out" && exit 1; }
  printf '%s\n' "$out"
  echo "checked: $(printf '%s\n' "$out" | sed -n 's/^ *Tests .*[^0-9]\([0-9][0-9]*\) passed.*/\1/p')"
fi
