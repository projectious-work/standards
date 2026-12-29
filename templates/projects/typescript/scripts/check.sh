#!/bin/sh
# The local gate. Every change passes it before a merge.
# package.json and pnpm-lock.yaml pin the version of every program.
set -eu
cd "$(dirname "$0")/.."

files=$(git ls-files -co --exclude-standard -- '*.ts' '*.js' ':!.standards' ':!.agents' ':!.claude')
test -n "$files" || { echo "error: no TypeScript or JavaScript file to check" >&2 && exit 1; }

pnpm exec prettier --check .
pnpm exec eslint .
pnpm exec tsc --noEmit
pnpm exec vitest run
