# Implementation Plan

Date: 2026-12-05
Repository: Agus27712/opencode-termux

## Objective

Build the upstream OpenCode CLI for native Termux on Android ARM64 (Bionic), without PRoot. Keep the command isolated as `opencode2` during initial testing; do not replace an existing `opencode` installation automatically.

## Candidate baseline (must pass preflight)

| Component | Candidate |
|---|---|
| OpenCode | `v2.4.2` |
| OpenCode commit | Resolve and record exact tag commit before build |
| Host/compile Bun | `1.4.4` (matches upstream `packageManager`) |
| Android Bun base | Matching `bun-v1.4.4` Android/aarch64 release asset; verify asset + SHA256 before use |
| OpenTUI | `@opentui/core 0.9.9` |
| OpenTUI Solid | `0.9.9` |
| PTY daemon package | `@opencode/pty 0.6.0` |
| bun-pty | `0.4.11` |
| Parcel watcher | `2.5.1` |
| NDK | r28b candidate |
| Zig | 0.16.0 candidate |

These values are a snapshot from the OpenCode v2.4.2 manifests, not yet a validated Android build matrix. The workflow must fail early if the matching Bun Android asset is absent.

## Build stages

### Stage 0 — preflight (cheap)

- Resolve the exact OpenCode tag commit SHA.
- Read and save the upstream root and package manifests.
- Confirm the expected Bun Android/aarch64 asset exists for the matching Bun version.
- Download release metadata and verify the Android base binary against the official SHA256 manifest.
- Confirm the Android NDK and Zig versions are available.
- Record all versions and hashes in a generated build manifest.

### Stage 1 — compatibility patches

Start with a small patch set based on the archived Astreele implementation, but rebase it against v2.4.2:
- CLI build target: add Android ARM64 compile target and use the official Android Bun base binary.
- Native module resolution: bundle `@parcel/watcher-android-arm64` rather than a nonexistent linux-android package name.
- PTY selection: route Android to the correct embedded native daemon/binary slot.
- OpenTUI loader: map Android runtime platform to a supported asset slot without passing unsupported ABI labels to the loader.
- Filesystem watcher: map Android to inotify.
- Any additional runtime patches must be driven by an observed failure and accompanied by a focused test.

Every patch must pass `git apply --check` against the pinned commit. Do not use `|| true` for patch application.

### Stage 2 — native dependencies

- Build OpenTUI as a Bionic shared library with Zig + NDK.
- Build PTY daemon and Rust PTY library for Android/Bionic if upstream packages do not provide compatible Android artifacts.
- Respect Termux writable paths (notably `TMPDIR`; do not assume `/tmp` is writable).
- Validate ELF machine, NEEDED entries, interpreter, exported symbols, and load behavior.
- Cache vendor artifacts by exact dependency version and SHA256. Never reuse a vendor built for a different version.

### Stage 3 — CLI compile

- Install JS dependencies with all target OS/CPU optional packages enabled.
- Apply only the pinned Android patches.
- Compile with the Android Bun base binary and the upstream-matching host Bun.
- Verify output is AArch64 and Bionic-compatible.
- Verify embedded native components and inspect the binary for unresolved host glibc dependencies.

### Stage 4 — packaging

Initial artifact:
- `opencode2-<OpenCode-version>-android-aarch64.zip`
- wrapper script `opencode2`
- binary `opencode2.bin` or single executable, depending on compile layout
- `SHA256SUMS`

Do not publish a Termux APT repository or package-manager feed in the first iteration. First prove the ZIP installation and upgrade/uninstall path. Add .deb/pacman packaging only after archive layout and package ownership are tested on-device.

### Stage 5 — CI and acceptance

GitHub Actions:
1. Resolve and pin source/dependency versions.
2. Check patch applicability.
3. Build native dependencies.
4. Build CLI.
5. Run shell syntax and package-layout tests.
6. Run ELF/dependency checks and generate checksums.
7. Upload artifacts (not a release) for manual device testing.

Real-device release gate:
- Termux native shell, Android ARM64.
- `opencode2 --version`.
- TUI startup and resize.
- Provider authentication/configuration.
- Read/write files in a project directory.
- Recursive directory watch.
- PTY and shell tool execution.
- Subprocess spawn/exit and signal handling.
- Clean exit and restart.
- Install, update, and uninstall without overwriting an existing `opencode`.

## Non-goals for the first milestone

- No V1 WebKit/JSC source build.
- No 32-bit Android.
- No x86_64 Android.
- No root, PRoot, or glibc compatibility layer.
- No automatic upstream sync/release until the first pinned build is stable.

## First implementation milestone

Create the pinned compatibility patch set for OpenCode v2.4.2 and add a preflight/patch-check GitHub Actions workflow. Do not start a long native build until the patch check and Android Bun asset check pass.
