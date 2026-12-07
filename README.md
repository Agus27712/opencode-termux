# OpenCode Termux

Native Android/Termux port and packaging project for the OpenCode CLI.

> Independent community project. Not affiliated with, endorsed by, or maintained by the OpenCode team.

## Current status

**The Android ARM64 `opencode2` binary has been built and published from OpenCode `v2.4.5`.** The build is produced by GitHub Actions for Android Bionic and is intended for native Termux use without PRoot or a glibc userspace.

The latest published build is [`opencode2-v2.4.5-android-10`](https://github.com/Agus27712/opencode-termux/releases/tag/opencode2-v2.4.5-android-10). `opencode2` remains a separate command and does not replace an existing `opencode` installation.

### Device validation status

The build/release being published does **not** itself verify that this current `v2.4.5` build works on a real device. The previously verified device milestone was an earlier working build where `opencode2 --version` ran and the interactive TUI started on Android ARM64 Termux. The current v2.4.5 release still needs on-device behavior checks before calling the latest version validated.

Still needing dedicated validation on the current build:

- Installation and upgrade in a clean Termux environment.
- `opencode2 --version` and interactive TUI startup.
- Provider authentication and real agent requests.
- Project file read/write and editing workflows.
- Recursive filesystem watching.
- PTY-backed shell/tool execution, terminal resize, and clean process exit.

Do not interpret successful CI build/release or a prior version's TUI startup as proof that these current-version behaviors have passed.

## Run in Termux

For an existing working installation:

```sh
opencode2 --version
opencode2
```

The `opencode2` command is intentionally separate from `opencode` to avoid overwriting another installation.

## Upstream release sync

The `Sync OpenCode upstream release` workflow checks for new stable releases in [`anomalyco/opencode`](https://github.com/anomalyco/opencode) hourly. It rejects drafts and prereleases, then dispatches the existing Android ARM64 preflight workflow with the exact upstream tag. The preflight is an initial gate, not an automatic update to your device or a guarantee of a successful build/release. Review the run and proceed through the established build/test/release path; the Termux install is not changed automatically.

You can also run the sync workflow manually and optionally provide an exact upstream release tag. Workflow runs are visible in [GitHub Actions](https://github.com/Agus27712/opencode-termux/actions).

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

The repository has GitHub Actions workflows for Android ARM64 preflight/building and diagnostic runtime/compatibility probes. The upstream-release sync workflow selects a stable upstream release and starts preflight; it does not claim that device runtime tests passed.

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
