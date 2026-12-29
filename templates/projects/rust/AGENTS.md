# AGENTS.md

Command line program in Rust. `README.md` says how to run it.

- `src/core.rs` holds the rules and uses no other module of this crate. `files.rs` reads and validates;
  `main.rs` wires both and prints.
- A new dependency states its purpose in `Cargo.toml`.
- The compiler sees only files that a `mod` names; the check of the format sees all.
- While you work: `sh scripts/check.sh`. Before a merge, commit and run `scripts/check merge > ../proof.txt`; the
  proof goes into the pull request and the squash message (`VER-068`).
