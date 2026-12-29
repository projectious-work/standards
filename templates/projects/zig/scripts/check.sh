#!/bin/sh
# The local gate. Every change passes it before a merge.
# With `lint` or `tests`, only this part runs and ends with the number of what it checked; scripts/check calls it so.
set -eu
cd "$(dirname "$0")/.."

while read -r program version; do
  have=$("$program" version 2>/dev/null || true)
  case "$have." in
    "$version".*) ;;
    *) echo "error: $program $version is needed, found: ${have:-none}" >&2 && exit 1 ;;
  esac
done <.tool-versions

files() {
  git ls-files -z -co --exclude-standard -- '*.zig' '*.zon' ':!.standards' ':!.agents' ':!.claude'
}
test -n "$(files | tr -d '\0')" || { echo "error: no Zig file to check" >&2 && exit 1; }

part=${1:-all}
case $part in
  all | lint | tests) ;;
  *) echo "error: expected lint, tests, or nothing" >&2 && exit 2 ;;
esac
if [ "$part" != tests ]; then
  files | xargs -0 zig fmt --check
  if files | xargs -0 grep -nE 'catch (\|_\| )?\{\}'; then
    echo "error: LNG-ZIG-014: handle the error or return it with try" >&2 && exit 1
  fi
  zig build
  echo "checked: $(files | tr -dc '\0' | wc -c)"
fi
if [ "$part" != lint ]; then
  zig build
  out=$(zig build test --summary all 2>&1) || { printf '%s\n' "$out" && exit 1; }
  printf '%s\n' "$out"
  sh tests/cli.sh zig-out/bin/starter-app
  echo "checked: $(printf '%s\n' "$out" | sed -n 's|^.*[^0-9]\([0-9][0-9]*\)/[0-9]* tests passed.*|\1|p' | tail -n 1)"
fi
