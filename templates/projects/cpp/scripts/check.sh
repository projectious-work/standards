#!/bin/sh
# The local gate. Every change passes it before a merge.
# With `lint` or `tests`, only this part runs and ends with the number of what it checked; scripts/check calls it so.
set -eu
cd "$(dirname "$0")/.."

# On macOS, only Apple's compiler finds the system headers by itself; clang-tidy needs their place.
if [ -z "${SDKROOT:-}" ] && [ "$(uname)" = Darwin ]; then
  SDKROOT=$(xcrun --show-sdk-path)
  export SDKROOT
fi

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

part=${1:-all}
case $part in
  all | lint | tests) ;;
  *) echo "error: expected lint, tests, or nothing" >&2 && exit 2 ;;
esac
build() {
  cmake --preset asan-ubsan
  cmake --build --preset asan-ubsan
}
if [ "$part" != tests ]; then
  files $sources '*.hpp' '*.hh' '*.hxx' '*.h' | xargs -0 clang-format --dry-run --Werror
  build
  files $sources | xargs -0 clang-tidy -p build/asan-ubsan --quiet
  doxygen Doxyfile
  echo "checked: $(files $sources '*.hpp' '*.hh' '*.hxx' '*.h' | tr -dc '\0' | wc -c)"
fi
if [ "$part" != lint ]; then
  build
  out=$(ctest --preset asan-ubsan 2>&1) || { printf '%s\n' "$out" && exit 1; }
  printf '%s\n' "$out"
  echo "checked: $(printf '%s\n' "$out" | sed -n 's/^.*tests passed.* out of \([0-9]*\)$/\1/p')"
fi
