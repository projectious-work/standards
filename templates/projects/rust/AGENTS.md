# AGENTS.md

Command line program in Rust. `README.md` says how to run it.

- `src/core.rs` holds the rules and uses no other module of this crate. `files.rs` reads and validates;
  `main.rs` wires both and prints.
- A new dependency states its purpose in `Cargo.toml`.
- The compiler sees only files that a `mod` names; the check of the format sees all.
- `sh scripts/check.sh` passes before every merge.
