#!/bin/sh
# The local gate. Every change passes it before a merge.
# go.mod pins Go and goimports.
set -eu
cd "$(dirname "$0")/.."

while read -r program version; do # .tool-versions pins what no lockfile does
  have=$("$program" --version 2>/dev/null | grep -Eo '[0-9]+(\.[0-9]+)+' | head -n 1 || true)
  case "$have." in
    "$version".*) ;;
    *) echo "error: $program $version is needed, found: ${have:-none}" >&2 && exit 1 ;;
  esac
done <.tool-versions

files=$(git ls-files -co --exclude-standard -- '*.go' ':!.standards' ':!.agents' ':!.claude')
test -n "$files" || { echo "error: no Go file to check" >&2 && exit 1; }

unformatted=$(go tool goimports -l .)
test -z "$unformatted" || { echo "error: run 'go tool goimports -w .': $unformatted" >&2 && exit 1; }
go vet ./...
golangci-lint run
go test -race ./...
