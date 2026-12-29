#!/bin/sh
# The local gate. Every change passes it before a merge.
# With `lint` or `tests`, only this part runs and ends with the number of what it checked; scripts/check calls it so.
# package.json and pnpm-lock.yaml pin the version of every program.
set -eu
cd "$(dirname "$0")/.."

for kind in html css; do
  files=$(git ls-files -co --exclude-standard -- "*.$kind" ':!.standards' ':!.agents' ':!.claude')
  test -n "$files" || { echo "error: no $kind file to check" >&2 && exit 1; }
done

part=${1:-all}
case $part in
  all | lint | tests) ;;
  *) echo "error: expected lint, tests, or nothing" >&2 && exit 2 ;;
esac
if [ "$part" != tests ]; then
  pnpm exec prettier --check .
  pnpm exec html-validate --ext html .
  pnpm exec stylelint '**/*.css'
  echo "checked: $(git ls-files -co --exclude-standard -- '*.html' '*.css' ':!.standards' ':!.agents' ':!.claude' | wc -l)"
fi
if [ "$part" != lint ]; then
  out=$(pnpm exec playwright test 2>&1) || { printf '%s\n' "$out" && exit 1; }
  printf '%s\n' "$out"
  echo "checked: $(printf '%s\n' "$out" | sed -n 's/^\(.*[^0-9]\)\{0,1\}\([0-9][0-9]*\) passed.*/\2/p')"
fi
