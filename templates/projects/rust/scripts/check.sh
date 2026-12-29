#!/bin/sh
# The local gate. Every change passes it before a merge.
# With `lint` or `tests`, only this part runs and ends with the number of what it checked; scripts/check calls it so.
# rust-toolchain.toml pins Rust, its formatter, and its linter.
set -eu
cd "$(dirname "$0")/.."

files=$(git ls-files -co --exclude-standard -- '*.rs' ':!.standards' ':!.agents' ':!.claude')
test -n "$files" || { echo "error: no Rust file to check" >&2 && exit 1; }

part=${1:-all}
case $part in
  all | lint | tests) ;;
  *) echo "error: expected lint, tests, or nothing" >&2 && exit 2 ;;
esac
if [ "$part" != tests ]; then
  cargo fmt --all --check
  # The same for files that no module names yet.
  git ls-files -z -co --exclude-standard -- '*.rs' ':!.standards' ':!.agents' ':!.claude' |
    xargs -0 rustfmt --check --edition 2024
  cargo clippy --all-targets --all-features --locked -- -D warnings
  RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --locked
  echo "checked: $(echo "$files" | wc -l)"
fi
if [ "$part" != lint ]; then
  out=$(cargo test --all-features --locked 2>&1) || { printf '%s\n' "$out" && exit 1; }
  printf '%s\n' "$out"
  echo "checked: $(printf '%s\n' "$out" | awk '/^test result: ok/ { n += $4 } END { print n }')"
fi
