---
name: scrim-smoke-test
description: >
  Build and exercise Scrim with a local HTTP page. Use for smoke tests,
  visible-text recall, hidden-content filtering, JavaScript execution,
  eval behavior, sessions, or macOS arm64 binary validation.
license: MIT
compatibility: Requires Cargo, Python 3, curl, and platform-specific tools.
---

# Scrim Smoke Test

## Workflow

1. Build the exact binary that will be tested.
2. Serve fixtures from a loopback local HTTP server.
3. Verify visible text, JavaScript-inserted text, and hidden text exclusion.
4. Verify eval success and eval-failure exit codes.
5. Verify session persistence when a session change is involved.
6. On macOS, verify the release binary is arm64.

```sh
cargo build --release --locked --manifest-path scrim/Cargo.toml
python3 nix/smoke.py scrim/target/release/scrim
```

For a macOS arm64 package:

```sh
MACOSX_DEPLOYMENT_TARGET=14.0 \
  cargo build --release --locked --manifest-path scrim/Cargo.toml
file scrim/target/release/scrim
lipo -archs scrim/target/release/scrim
```

## Assertions

- Visible text is present.
- Hidden inline and stylesheet text is absent.
- Page JavaScript mutates the DOM.
- A thrown eval error exits 1, emits no stdout, and includes the error text.
- A successful eval result is printed, followed by page text.
- Session markers survive through later session commands.
- QuickJS and V8 fixtures both pass when engine parity is in scope.
