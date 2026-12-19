---
name: rust-browser-engine
description: >
  Work on Scrim Rust browser behavior: DOM/CSS, native and JavaScript engines,
  QuickJS/V8 selection, network, sessions, forms, locators, or screenshots.
  Use for engine bugs and browser behavior changes.
license: MIT
compatibility: Requires Cargo, Rust, and this Scrim checkout.
---

# Rust Browser Engine

## Boundaries

- Reading behavior lives in `scrim/src/native.rs`, `scrim/src/qjs.rs`,
  `scrim/src/v8js.rs`, `scrim/src/css.rs`, and `scrim/js/`.
- Sessions and browser actions live in `scrim/src/session.rs`.
- Network and proxy behavior live in `scrim/src/net.rs`.
- Screenshot-only layout and paint live in `scrim/src/render.rs`.
- Keep no-layout reading separate from screenshot rendering.

## Workflow

1. Identify the engine path: script-less/native, QuickJS below 256 KB, or V8
   at or above 256 KB.
2. Read the matching Rust and JavaScript implementations before editing.
3. Preserve visible-text, hidden-content, DOM edit, navigation, and eval semantics.
4. Keep proxy behavior fail-closed and never log proxy credentials.
5. Add a focused Rust test or a hermetic local HTTP fixture.
6. Build and run the smallest relevant test set:

```sh
cargo test --locked --manifest-path scrim/Cargo.toml
cargo build --release --manifest-path scrim/Cargo.toml
python3 nix/smoke.py scrim/target/release/scrim
```

## Engine invariants

- QuickJS and V8 must expose compatible page and eval behavior.
- Hidden inline CSS, stylesheet CSS, and `content-visibility` must not leak text.
- Session state must replay DOM edits and navigation consistently.
- Eval errors return exit status 1 and no successful stdout payload.
- Virtual-time and settle behavior must not hide in-flight work.
- Screenshot code may use Blitz, layout, fonts, and paint; text reading must not.
