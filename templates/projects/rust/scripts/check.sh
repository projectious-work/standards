#!/bin/sh
# The local gate. Every change passes it before a merge.
# rust-toolchain.toml pins Rust, its formatter, and its linter.
set -eu
cd "$(dirname "$0")/.."

files=$(git ls-files -co --exclude-standard -- '*.rs' ':!.standards' ':!.agents' ':!.claude')
test -n "$files" || { echo "error: no Rust file to check" >&2 && exit 1; }

cargo fmt --all --check
cargo clippy --all-targets --all-features --locked -- -D warnings
RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --locked
cargo test --all-features --locked
