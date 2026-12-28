#!/bin/sh
# The local gate. Every change passes it before a merge.
# rust-toolchain.toml pins Rust, its formatter, and its linter.
set -eu
cd "$(dirname "$0")/.."

files=$(git ls-files -co --exclude-standard -- '*.rs' ':!.standards' ':!.agents' ':!.claude')
test -n "$files" || { echo "error: no Rust file to check" >&2 && exit 1; }

cargo fmt --all --check
# The same for files that no module names yet.
git ls-files -z -co --exclude-standard -- '*.rs' ':!.standards' ':!.agents' ':!.claude' |
  xargs -0 rustfmt --check --edition 2024
cargo clippy --all-targets --all-features --locked -- -D warnings
RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --locked
cargo test --all-features --locked
