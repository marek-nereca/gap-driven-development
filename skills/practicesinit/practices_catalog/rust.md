# Rust

## Detect

`Cargo.toml`, `Cargo.lock`, `*.rs`. Tool configs: `clippy.toml`, `[lints]` in `Cargo.toml`,
`#![deny(...)]` / `#![warn(...)]` crate attributes, `deny.toml` (cargo-deny), `rustfmt.toml`.

## Language rules

| Key | Rule | Default limit | Check |
|-----|------|---------------|-------|
| rs.no-unwrap | No `unwrap` / `expect` / `panic!` in library code; errors are returned | 0 | clippy `unwrap_used`, `expect_used`, `panic` |
| rs.errors | *supports EC-02* — Libraries define typed errors (`thiserror`); binaries add context (`anyhow`) at the top | — | review |
| rs.unsafe | `unsafe` only with a `// SAFETY:` comment; crates without a need `#![forbid(unsafe_code)]` | 0 | clippy `undocumented_unsafe_blocks`, `unsafe_code` lint |
| rs.no-global-mut | *supports CQ-06* — No `static mut`; global state only immutable or behind an owned type passed in | — | `static_mut_refs` lint, review for `OnceLock<Mutex<…>>` globals |
| rs.visibility | *supports AR-01, CQ-14* — Layering via module privacy: items `pub(crate)` or private unless part of the public API | — | `unreachable_pub` lint |
| rs.async-blocking | *supports EC-05* — No blocking calls in async code | — | review / clippy `await_holding_lock` |
| rs.ownership | Prefer borrowing over `clone()` to satisfy the checker | 0 findings | clippy `redundant_clone` |

## Tool map

| Rule | Tool | Rule id | Config key |
|------|------|---------|------------|
| CQ-01 | clippy | `too_many_lines` (pedantic) | `too-many-lines-threshold = 30` |
| CQ-02 | clippy | `too_many_arguments` | `too-many-arguments-threshold = 5` |
| CQ-03 | clippy | `excessive_nesting` | `excessive-nesting-threshold = 3` |
| CQ-04 | clippy | `cognitive_complexity` (nursery) | `cognitive-complexity-threshold = 15` |
| CQ-05 | lizard / script | | |
| CQ-08 | rustc | `dead_code`, `unused_*`; cargo-udeps / cargo-machete for SE-05 | |
| CQ-09 | jscpd | | |
| CQ-17 | rustc / clippy | exhaustive `match` (compiler); `wildcard_enum_match_arm`, `match_wildcard_for_single_variants` for silent `_` arms | |
| EC-07 | rustc | `Option` / `Result` in signatures (compiler); review for sentinel values | |
| AR-08 | cargo-modules / review | | |
| EC-01 | clippy | `let_underscore_must_use`, review for ignored `Result` | |
| TC-01 | clippy on `#[cfg(test)]` with a separate threshold, or lizard | | `60` |
| SE-04 | cargo-audit / cargo-deny `advisories` | | `deny.toml` |
| SE-05 | cargo-machete / cargo-udeps | | |
| EN-03 | grep | `#[allow(`, `#![allow(`, `#[expect(` (clippy and rustc lints) | |
