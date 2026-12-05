# Technical Audit: OpenCode Termux Port

Audit date: 2026-12-05

## Scope

Read-only review of the public reference repository `guysoft/opencode-termux`:
- `.github/workflows/build.yml`
- `scripts/env-v2.sh`
- `scripts/build-bun-android.sh`
- `scripts/build-opentui-v2.sh`
- `scripts/build-opencode2-android.sh`
- `scripts/make-packages-v2.sh`
- `patches/bun/android-seccomp-sigsys.patch`
- repository README and published workflow history

This is a source/configuration audit, not a successful build or real-device verification.

## Executive decision

Use the reference project's V2 pipeline as the technical starting point. Do not copy V1's full Bun + WebKit/JSC + ICU + TinyCC build unless V2 proves unusable for the OpenCode version we select.

V2 is materially simpler:
- Bun Android target with an Android seccomp compatibility patch.
- OpenTUI built as an Android/Bionic shared library.
- OpenCode CLI built for `linux-arm64-android`.
- Separate package layout for the `opencode2` command.

The V2 path is promising, but the reference repository's V2 scripts are not currently a drop-in GitHub-hosted CI workflow.

## Verified findings

### 1. Reference workflow is V1, not V2

The checked-in `.github/workflows/build.yml`:
- Runs on `self-hosted`.
- Uses V1 Bun 1.2.13 and WebKit/JSC build steps.
- Has a six-hour timeout and expects a large local work disk.
- Publishes V1 package names and command `opencode`.

The README documents V2 scripts separately, but this workflow does not orchestrate the V2 build. We must write our own V2 workflow rather than copying this workflow and assuming it builds V2.

### 2. V2 environment is tied to the original maintainer's machine

`scripts/env-v2.sh` defaults to machine-specific paths:
- `/home/guy/Android/Sdk/ndk/28.2.13676358`
- `/home/guy/.local/zig/zig-x86_64-linux-0.16.0/zig`
- `/home/guy/.local/bin/bun`
- `/home/guy/workspace/opencode/oc-v2`

These must be replaced by runner-neutral defaults and explicit workflow setup. The scripts already allow environment overrides, which makes this a contained change.

### 3. OpenTUI build has a configuration inconsistency to resolve

`env-v2.sh` exposes `ANDROID_API`, but `build-opentui-v2.sh` writes the Zig libc configuration with:
`crt_dir=.../aarch64-linux-android/29`

That hard-coded API level should be derived from `ANDROID_API`, and the workflow should verify that the selected NDK actually contains the expected sysroot library directory.

The OpenTUI patch is applied with `git apply ... || true`. This can hide a failed or already-applied patch. Replace it with an explicit idempotent check: detect whether the patch is already present; otherwise apply it and fail on an unexpected mismatch.

### 4. Bun seccomp patch is a critical runtime compatibility component

The V2 Bun patch installs a SIGSYS handler to translate seccomp-generated `SIGSYS` traps into `ENOSYS` for syscalls that have fallback behavior. It also adjusts Bun signal forwarding and spawn behavior.

Do not remove this patch merely because a build succeeds. Runtime smoke tests must exercise process spawning and file operations under Android's seccomp policy. The patch must be checked against the exact Bun source revision selected for our build.

### 5. OpenCode build expects an externally prepared worktree

`build-opencode2-android.sh` uses `OPENCODE_WORKTREE` and `HOST_BUN` from the environment. It does not clone or checkout the OpenCode source itself. A clean CI workflow must explicitly checkout/pin OpenCode and install the pinned host Bun before invoking it.

The script selects target `opencode2-linux-arm64-android`, skips the web UI, and expects the OpenTUI library to exist. These assumptions need to be tested against the chosen OpenCode revision.

### 6. Packaging needs independent validation

The package script produces ZIP, Termux pacman, and DEB artifacts, with V2 installed under `bin/` and `libexec/opencode2/` to avoid collisions with V1. This side-by-side layout is a good design.

Before adopting it:
- Inspect archive paths for both pacman and DEB packages.
- Install and uninstall each format on a clean Termux environment.
- Verify wrapper path resolution from both extracted ZIP and installed package.
- Verify `libopentui.so` loading and `LD_LIBRARY_PATH`.
- Replace maintainer-specific metadata with project metadata.
- Generate and verify SHA-256 checksums for every release artifact.

## Proposed implementation for this repository

1. Keep our repository independent; do not vendor upstream source trees.
2. Pin exact OpenCode, Bun, OpenTUI, Zig, and NDK revisions/versions in one documented build configuration.
3. Make V2 scripts runner-neutral with no maintainer-specific absolute paths.
4. Add a GitHub-hosted Linux ARM64 cross-build workflow only after checking its disk/RAM/time feasibility. If GitHub-hosted limits are insufficient, document the exact self-hosted runner requirements rather than silently depending on a local machine.
5. Add CI checks for ELF architecture, Android interpreter/dependencies, shared-library presence, package archive paths, checksums, and wrapper shell syntax.
6. Treat real Termux device testing as a release gate: startup, `--version`, TUI rendering, provider login/config, file read/write, shell command execution, subprocess handling, and clean exit.
7. Publish a release only after device verification. A successful cross-build alone is not proof of Android runtime compatibility.

## Risks / open verification items

- V2's official Bun Android target and the extra seccomp patch must be validated together against one pinned Bun revision.
- The reference README describes tested versions and devices, but those claims do not transfer automatically to this fork or a newer upstream revision.
- GitHub-hosted runner capacity may not be sufficient; measure before committing to a fully hosted build.
- OpenCode CLI/TUI APIs and build target names can change upstream. Pin commits and run a small compatibility probe before a full build.
- Package archive layout and dynamic library loading remain unverified by this audit.

## Status

Audit complete. No build scripts, patches, or workflow files have been copied into this repository yet. The next safe change is to add a runner-neutral V2 build configuration and a CI validation workflow, then run a build and device smoke test.
