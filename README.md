# OpenCode Termux

Native Android/Termux port and packaging project for the OpenCode CLI.

> Independent community project. Not affiliated with, endorsed by, or maintained by the OpenCode team.

## Current status

**An Android ARM64 `opencode2` build based on OpenCode `v2.4.5` has been published.** The build is intended for native Termux use on Android Bionic without PRoot or a glibc userspace.

Latest published build: [`opencode2-v2.4.5-android-10`](https://github.com/Agus27712/opencode-termux/releases/tag/opencode2-v2.4.5-android-10). `opencode2` is intentionally separate from `opencode` and does not replace an existing installation.

### Device validation status

The current v2.4.5 build has **not yet been confirmed by the maintainer on-device**. A previous working build was verified on a real Android ARM64 Termux device: `opencode2 --version` ran and the interactive TUI started. That earlier check does not certify this v2.4.5 build or all features.

Still to validate on the current build:

- Installation and upgrade in a clean Termux environment.
- `opencode2 --version` and interactive TUI startup.
- Provider authentication and real agent requests.
- Project file read/write and editing workflows.
- Recursive filesystem watching.
- PTY-backed shell/tool execution, terminal resize, and clean process exit.

Do not treat a successful CI build/release or earlier-version TUI startup as proof these current-version behaviors passed.

## Run in Termux

For an existing working installation:

```sh
opencode2 --version
opencode2
```

## Upstream release sync

The [`Sync OpenCode upstream release`](.github/workflows/sync-opencode-release.yml) workflow polls the stable Releases API for [`anomalyco/opencode`](https://github.com/anomalyco/opencode) hourly. It selects only published stable releases, skips a version already published in this repository, and dispatches the existing versioned Android ARM64 source-build workflow with the exact upstream tag. You can also run it manually and provide a specific stable release tag.

This automation starts the CI build path; it does not modify a Termux device or claim runtime validation. Review the build, device test, and release results separately. The build workflow publishes only after its configured build and validation steps succeed.

## Project goals

- Run OpenCode directly in Termux on Android ARM64 (AArch64/Bionic).
- Avoid PRoot, chroot, root access, and a required glibc userspace.
- Keep Android-specific changes isolated from upstream OpenCode.
- Build reproducible artifacts with GitHub Actions.
- Validate native runtime behavior on a real Termux device.

## Upstream and technical references

- [OpenCode upstream](https://github.com/anomalyco/opencode)
- [Termux reference implementation](https://github.com/guysoft/opencode-termux)
- [Pure-Bionic implementation prior art](https://github.com/Astreele/opencode-android) (archived)

Project notes:
- [Technical Audit](docs/technical-audit.md)
- [Implementation Plan](docs/implementation-plan.md)
- [Stage 1 Compatibility Spike](docs/stage-1-compatibility-spike.md)

## Build and CI status

The repository has workflows for Android ARM64 preflight/building and diagnostic runtime/compatibility probes. The upstream-release sync workflow dispatches the versioned source-build workflow; it does not imply that on-device runtime tests passed.

- [GitHub Actions](https://github.com/Agus27712/opencode-termux/actions)
- [Android preflight workflow](.github/workflows/android-preflight.yml)
- [Android source build workflow](.github/workflows/build-opencode2-source.yml)
- [Android runtime probe workflow](.github/workflows/android-runtime-probe.yml)
- [Upstream release sync workflow](.github/workflows/sync-opencode-release.yml)

## Target platform

- Android ARM64 (AArch64).
- Termux / Android Bionic.
- No root.
- No PRoot, chroot, Alpine, or glibc compatibility layer.

## License

License and third-party notices will be finalized after the implementation strategy and reused components are audited. OpenCode and its dependencies retain their respective licenses.
