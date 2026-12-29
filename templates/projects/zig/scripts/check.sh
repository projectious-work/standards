#!/bin/sh
# The local gate. Every change passes it before a merge.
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

files | xargs -0 zig fmt --check
zig build
zig build test
sh tests/cli.sh zig-out/bin/starter-app
