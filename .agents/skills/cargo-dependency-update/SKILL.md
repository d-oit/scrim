---
name: cargo-dependency-update
description: >
  Update or review Scrim Cargo dependencies. Use for Cargo.lock changes,
  registry dependencies, pinned Git dependencies, rusty_v8, Blitz, or build
  compatibility updates.
license: MIT
compatibility: Requires Rust and Cargo with network access for dependency resolution.
---

# Cargo Dependency Update

## Workflow

1. Change the manifest minimally or update the existing lockfile.
2. For a direct dependency update, explain why and keep the version pinned if
   native ABI compatibility requires it.
3. Preserve exact Git revisions for Blitz and anyrender.
4. Preserve the exact rusty_v8 pin and synchronized Nix archive.
5. Resolve and test with `--locked` where possible.
6. Inspect the final dependency diff for unexpected upgrades.

```sh
cargo update --manifest-path scrim/Cargo.toml
cargo test --locked --manifest-path scrim/Cargo.toml
cargo build --release --locked --manifest-path scrim/Cargo.toml
```

## High-risk dependencies

- `v8 = "=..."` and `build-dependencies.v8`: never change separately.
- Blitz and anyrender: revisions and feature sets must remain mutually compatible.
- `stylo`, `blitz-*`, `anyrender*`, `peniko`, `parley`, and `fontique` affect
  screenshot rendering and may require a focused screenshot smoke test.
- `html5ever`, `rquickjs`, `ureq`, and `url` affect core reading behavior.
- Transitive lockfile changes are evidence; verify that no unrelated package set
  moved.
