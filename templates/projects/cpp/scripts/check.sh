#!/bin/sh
# The local gate. Every change passes it before a merge.
set -eu
cd "$(dirname "$0")/.."

while read -r program version; do
  have=$("$program" --version 2>/dev/null | grep -Eo '[0-9]+(\.[0-9]+)+' | head -n 1 || true)
  case "$have." in
    "$version".*) ;;
    *) echo "error: $program $version is needed, found: ${have:-none}" >&2 && exit 1 ;;
  esac
done <.tool-versions

files() { # <pattern>...: files that git tracks or could track
  git ls-files -z -co --exclude-standard -- "$@" ':!.standards' ':!.agents' ':!.claude'
}
sources='*.cpp *.cc *.cxx'
set -f # the patterns are for git
test -n "$(files $sources | tr -d '\0')" || { echo "error: no C++ file to check" >&2 && exit 1; }

files $sources '*.hpp' '*.hh' '*.hxx' '*.h' | xargs -0 clang-format --dry-run --Werror
cmake --preset asan-ubsan
cmake --build --preset asan-ubsan
files $sources | xargs -0 clang-tidy -p build/asan-ubsan --quiet
ctest --preset asan-ubsan
doxygen Doxyfile
