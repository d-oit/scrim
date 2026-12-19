---
name: nix-package
description: >
  Work on Scrim's Nix flake or package expression. Use for flake checks,
  V8 archive hashes, Cargo hashes, source roots, install checks, or
  x86_64-linux packaging.
license: MIT
compatibility: Requires Nix with flakes enabled on x86_64-linux.
---

# Nix Package

## Files

- `flake.nix`: package and default output wiring.
- `nix/package.nix`: Rust package, V8 archive, hashes, and install checks.
- `nix/smoke.py`: packaged CLI behavior.
- `flake.lock`: pinned nixpkgs input.

## Workflow

1. Keep the manifest version and Nix package version derived from the manifest.
2. Keep the V8 version and archive hash synchronized with `scrim/Cargo.toml`.
3. Keep `cargoHash` synchronized with `scrim/Cargo.lock`.
4. Keep install-check behavior on the packaged binary.
5. Evaluate and build before packaging changes are complete.

```sh
nix flake check --no-build --no-update-lock-file
nix build -L --option sandbox true --no-update-lock-file .#scrim
nix run --no-update-lock-file .#scrim -- --version
```

## Failure handling

- A hash mismatch means the expected store input or dependency hash changed.
  Inspect the exact old and new hash rather than broadening hashes.
- An unsupported V8 target must have an explicit hash or a clear platform
  platform error; do not silently fall back.
- Install-check failures must run the packaged binary, not a workspace binary.
- Do not update `flake.lock` casually; record why the nixpkgs input changed.
