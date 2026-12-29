#!/bin/sh
# The local gate. Every change passes it before a merge.
# package.json and pnpm-lock.yaml pin the version of every program.
set -eu
cd "$(dirname "$0")/.."

for kind in html css; do
  files=$(git ls-files -co --exclude-standard -- "*.$kind" ':!.standards' ':!.agents' ':!.claude')
  test -n "$files" || { echo "error: no $kind file to check" >&2 && exit 1; }
done

pnpm exec prettier --check .
pnpm exec html-validate --ext html .
pnpm exec stylelint '**/*.css'
pnpm exec playwright test
