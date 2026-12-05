# Stage 1 — Compatibility Spike Findings

Date: 2026-12-05
Target: OpenCode v2.4.2
Upstream commit: `fc31a485317970bcf6be7b431a9830aaef875731`
Preflight run: [47489664041](https://github.com/Agus27712/opencode-termux/actions/runs/47489664041)

## Preflight result

The preflight completed successfully. It pinned the OpenCode source and resolved these upstream versions:

| Component | Resolved value |
|---|---|
| OpenCode | `v2.4.2` |
| Bun | `1.4.4` |
| OpenTUI core / solid | `0.9.9 / 0.9.9` |
| `@opencode/pty` | `0.6.0` |
| `bun-pty` | `0.4.11` |
| `@parcel/watcher` | `2.5.1` |
| Bun Android asset | `bun-linux-aarch64-android.zip` |
| Bun Android SHA-256 | `d72e42c60e895ccbc16144bb1e0e0ad7ee384841c35b5501a7ec28b4d6d759c9` |

This verifies source/dependency resolution and the official Bun asset checksum. It does not verify an OpenCode build or Android runtime behavior.

## Source-level findings

Reviewed upstream files at the pinned tag:

- `packages/cli/script/build.ts`
- `packages/cli/script/opencode-pty.ts`
- `packages/cli/package.json`
- `packages/core/src/filesystem/watcher-binding.ts`
- `packages/core/src/filesystem/watcher.ts`
- `packages/core/src/persistent-pty/pty-binding.ts`
- `packages/core/src/persistent-pty/binary.bun.ts`
- `packages/core/src/pty/pty.bun.ts`

### 1. CLI target matrix has no Android target

`packages/cli/script/build.ts` declares a fixed `allTargets` matrix containing Linux, macOS, and Windows only. Its target type only models `musl` as a Linux ABI. An Android target cannot currently be selected through `OPENCODE_TARGET`.

**Required work:** add an explicit Android ARM64 build target and a deliberate compile-target mapping. Do not simply label Android as glibc or musl.

### 2. Parcel watcher resolution is Linux-libc-specific

The build plugin currently constructs the package name as:

`@parcel/watcher-${os}-${arch}-${glibc|musl}`

For Linux ARM64 it resolves `@parcel/watcher-linux-arm64-glibc` or `-musl`. The upstream CLI manifest lists those packages, but no Android/Bionic watcher package.

At runtime, `watcher-binding.ts` builds a package name from `process.platform`, `process.arch`, and `OPENCODE_LIBC`. The watcher service selects `inotify` when `process.platform === "linux"`.

**Required work:** provide a Bionic-compatible watcher binding or an explicit Android fallback. First probe what `process.platform` reports in the official Bun Android binary; do not assume it reports `android` or `linux`. Validate recursive watching on a real Termux device.

### 3. Persistent PTY resolver explicitly rejects Android

`packages/cli/script/opencode-pty.ts` accepts only `darwin`, `linux`, and `win32`, and only `arm64` or `x64`. It returns `undefined` for Android. The CLI build plugin then embeds no persistent PTY daemon asset.

Separately, `packages/core/src/pty/pty.bun.ts` imports `bun-pty` for interactive PTY handling. The presence of `bun-pty@0.4.11` in the manifest is not proof that its native implementation supports Android/Bionic.

**Required work:** treat persistent PTY daemon and interactive `bun-pty` as two separate compatibility problems. Build or port the Android daemon/library as needed, and add spawn/resize/signal tests. Do not silently ship with an undefined daemon and claim shell support.

### 4. OpenTUI remains a native-library blocker

The CLI build uses `createSolidTransformPlugin()` from `@opentui/solid/bun-plugin`, and the build script sets `process.env.OPENTUI_LIBC` only for Linux targets. The successful preflight merely resolved OpenTUI versions; it did not build or load OpenTUI for Bionic.

**Required work:** inspect the exact OpenTUI 0.9.9 runtime loader and build scripts, then produce a Bionic ARM64 renderer/library. Verify library loading and terminal rendering in Termux.

## Recommended implementation order

1. Add a reproducible probe that runs the official Bun Android binary and records `process.platform`, `process.arch`, libc/runtime details, file operations, and subprocess behavior.
2. Rebase the Android CLI target patch against the exact pinned source commit.
3. Implement and test the Bionic OpenTUI build/load path.
4. Implement watcher binding/fallback and verify recursive watch behavior.
5. Implement persistent PTY daemon and interactive PTY support independently.
6. Only then attempt the full CLI compile and package it under the isolated command `opencode2`.

## Current status

- [x] Stage 0 preflight: passed.
- [x] Pinned upstream source and dependency versions.
- [x] Verified official Bun Android ARM64 asset exists and checksum is present.
- [x] Inspected the current upstream build, watcher, and PTY integration points.
- [ ] Bun Android runtime probe.
- [ ] Android target patch.
- [ ] Bionic OpenTUI.
- [ ] Android watcher.
- [ ] Android PTY.
- [ ] Full CLI compile.
- [ ] Real-device Termux smoke tests.

No Android patch or binary is claimed to exist at this stage.
