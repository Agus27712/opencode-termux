# Technical Audit: OpenCode Termux Port

Audit date: 2026-12-05

## Scope

Read-only review of:
- `guysoft/opencode-termux`: README, V1 workflow, V2 environment/build/package scripts, Bun seccomp patch.
- `Astreele/opencode-android` (archived): README, weekly build workflow, Android CLI/watcher patches, Makefile, vendor strategy, and technical report.
- Official `anomalyco/opencode` release information.

This is a source/configuration audit, not a successful build or real-device verification of this repository.

## Executive decision

**Do not copy the V1 pipeline. Do not copy either reference repository wholesale.**

Use the newer pure-Bionic architecture documented by Astreele as the primary design reference, and use guysoft's V2 work as supporting prior art for OpenTUI and Android runtime issues.

The Astreele implementation is more complete than guysoft V2:
- Uses Bun's official Android base binary rather than building the Bun runtime from source.
- Patches OpenCode's CLI build target and native module resolution for Android.
- Builds/embeds a Bionic OpenTUI renderer.
- Handles Android file watching and PTY dependencies.
- Includes packaging, checksums, automated tests, and device smoke-test procedures.

However, Astreele's repository is archived and its report is pinned to OpenCode v2.0.24. Official upstream has moved beyond that version (v2.4.2 was visible in the release results on this audit date). Its patches must not be assumed to apply to current upstream.

## Reference A: guysoft/opencode-termux

### 1. Checked-in workflow is V1, not V2

The checked-in `.github/workflows/build.yml`:
- Runs on `self-hosted`.
- Uses V1 Bun 1.2.13 and WebKit/JSC build steps.
- Has a six-hour timeout and expects a large local work disk.
- Publishes V1 package names and command `opencode`.

The README documents V2 scripts separately, but this workflow does not orchestrate the V2 build. We must write our own workflow rather than copying this workflow and assuming it builds V2.

### 2. V2 environment is tied to the original maintainer's machine

`scripts/env-v2.sh` defaults to machine-specific paths:
- `/home/guy/Android/Sdk/ndk/28.2.13676358`
- `/home/guy/.local/zig/zig-x86_64-linux-0.16.0/zig`
- `/home/guy/.local/bin/bun`
- `/home/guy/workspace/opencode/oc-v2`

These must be replaced by runner-neutral defaults and explicit workflow setup. The scripts allow environment overrides, which makes this a contained change.

### 3. OpenTUI build has a configuration inconsistency

`env-v2.sh` exposes `ANDROID_API`, but `build-opentui-v2.sh` writes the Zig libc configuration with:
`crt_dir=.../aarch64-linux-android/29`

That hard-coded API level should be derived from `ANDROID_API`, and the workflow should verify that the selected NDK contains the expected sysroot library directory.

The OpenTUI patch is applied with `git apply ... || true`. This can hide a failed or already-applied patch. Replace it with an explicit idempotent check and fail on unexpected mismatch.

### 4. Bun seccomp patch is a critical runtime component

The V2 Bun patch installs a SIGSYS handler to translate seccomp-generated `SIGSYS` traps into `ENOSYS` for syscalls that have fallback behavior. It also adjusts Bun signal forwarding and spawn behavior.

Do not remove this patch merely because a build succeeds. Runtime smoke tests must exercise process spawning and file operations under Android's seccomp policy. The patch must be checked against the exact Bun source revision selected for a build.

### 5. OpenCode build expects an externally prepared worktree

`build-opencode2-android.sh` uses `OPENCODE_WORKTREE` and `HOST_BUN` from the environment. It does not clone or checkout OpenCode itself. A clean CI workflow must explicitly checkout/pin OpenCode and install the pinned host Bun.

It selects target `opencode2-linux-arm64-android`, skips the web UI, and expects the OpenTUI library to exist. These assumptions need testing against the selected upstream revision.

### 6. Packaging needs independent validation

The package script produces ZIP, Termux pacman, and DEB artifacts, with V2 installed under `bin/` and `libexec/opencode2/` to avoid collisions with V1. The side-by-side layout is useful.

Before adopting it:
- Inspect archive paths for pacman and DEB packages.
- Install and uninstall each format on clean Termux.
- Verify wrapper path resolution from ZIP and installed package.
- Verify `libopentui.so` loading and `LD_LIBRARY_PATH`.
- Replace maintainer-specific metadata.
- Generate and verify SHA-256 checksums.

## Reference B: Astreele/opencode-android (archived)

### 1. Architecture

The repository's report describes a more complete pure-Bionic approach:
- Use Bun's official Android/aarch64 base binary with `bun build --compile`.
- Patch OpenCode's CLI build target to accept Android.
- Resolve the real `@parcel/watcher-android-arm64` binding.
- Map Android filesystem watching to inotify.
- Build a Bionic `libopentui.so` with Zig and Android NDK.
- Build Android-compatible PTY daemon and Rust PTY library.
- Embed native components into the standalone CLI and package the result.
- Test TUI, file watching, PTY/shell execution, and service lifecycle on-device.

This avoids the expensive V1 Bun + WebKit/JSC source build and is a stronger starting architecture than guysoft's early V2 scripts.

### 2. Important limitations

- GitHub repository metadata identifies this project as archived; treat it as prior art, not an actively maintained dependency.
- Its detailed report targets OpenCode v2.0.24. Upstream had reached v2.4.2 by this audit date.
- Its patches modify internal OpenCode build files and runtime package resolution. These are version-sensitive and must be rebased/audited against the exact upstream tag selected for our project.
- Its workflow builds multiple native components and prunes the GitHub runner disk. This is not a trivial one-step compile.
- Vendor binaries must be provenance-checked, checksum-verified, and rebuilt when their upstream native dependency version changes.

### 3. Reusable design ideas

- Pin the OpenCode tag and derive Bun/OpenTUI/PTY dependency versions from that tag's manifests.
- Check for the official Bun Android base asset before starting expensive build steps.
- Use small, explicit patches with `git apply --check`; fail loudly on drift.
- Build native libraries only when a version-matched, checksum-verified vendor is unavailable.
- Verify ELF architecture and Bionic dependencies before packaging.
- Keep packaging, CI tests, and real-device smoke tests as separate gates.
- Make installer behavior explicit; never silently overwrite an existing Termux `opencode` command.
- Publish SHA256 checksums and test package install/uninstall behavior.

## Current upstream compatibility

The official OpenCode releases page showed v2.4.2 on 2026-12-05. Astreele's documented implementation is based on v2.0.24, and guysoft's V2 scripts use older OpenCode/Bun/OpenTUI versions.

Therefore, the first implementation task is a **compatibility spike against a pinned current upstream v2 tag**, not a full build copied from an older reference.

## Proposed implementation for Agus27712/opencode-termux

1. Keep this repository independent; do not vendor entire upstream source trees.
2. Select and pin one upstream OpenCode v2 tag. Record its commit SHA and derive Bun, OpenTUI, PTY, and watcher dependency versions from its manifests.
3. Check that the matching official Bun release publishes the Android/aarch64 base binary.
4. Build a small compatibility probe: apply only the CLI Android target and native module resolution changes, then compile a minimal CLI binary.
5. Add Bionic OpenTUI and PTY builds/patches only as required by that exact upstream tag.
6. Make every script runner-neutral. No maintainer-specific absolute paths.
7. Add GitHub Actions stages: resolve/pin versions, check patches, build native dependencies, compile CLI, validate ELF/package contents, run shell tests, upload artifacts.
8. Test on a real Termux ARM64 device before creating a public release.

## Release gates

A successful GitHub Actions build is not sufficient. Release only after:
- ELF machine is AArch64 and the interpreter/dependencies are Android/Bionic-compatible.
- No unresolved glibc dependency such as `libc.so.6`.
- Required native libraries load under Termux.
- `--version`, TUI rendering, file read/write, recursive watching, PTY spawn, shell command execution, and clean exit pass on-device.
- ZIP/package installation and uninstall are verified.
- SHA-256 checksums validate.

## Status

Audit complete. No upstream source or patch has been copied into this repository. The next implementation step is a small compatibility spike against the selected current upstream tag, then build automation after the patch surface is known.
