# OpenCode Termux

Native Android/Termux port and packaging project for the OpenCode CLI.

> Independent community project. Not affiliated with, endorsed by, or maintained by the OpenCode team.

## Current status

**Milestone reached: `opencode2` successfully launches on a real Android ARM64 device running Termux, without PRoot or a glibc userspace.**

The earlier OpenTUI startup blocker caused by a glibc `libm.so.6` dependency has been addressed in the working build. The command remains isolated as `opencode2` and does not replace an existing `opencode` installation.

### Verified on-device

- Android ARM64 / AArch64.
- Native Termux execution (no root, PRoot, chroot, or Alpine).
- `opencode2 --version` executes.
- Interactive `opencode2` launch succeeds and the TUI starts.

This confirms interactive startup on the tested device. It does **not** certify every feature or a reproducible public release.

### Still requires dedicated validation

- Provider authentication and real agent requests.
- Project file read/write and editing workflows.
- Recursive filesystem watching.
- PTY-backed shell/tool execution, resize, and clean process exit.
- Install, upgrade, and uninstall from a clean Termux environment.
- Reproducible GitHub Actions build, artifact checksums, and release packaging.

Do not interpret successful TUI startup as proof that these remaining paths have passed.

## Run in Termux

For an existing working installation:

```sh
opencode2 --version
opencode2
```

The `opencode2` command is intentionally separate from `opencode` to avoid overwriting another installation.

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

The repository contains GitHub Actions workflows and compatibility probes developed during the port. Earlier preflight and runtime-probe workflows were diagnostic stages; they should not be confused with the successful device-side launch now achieved.

- [GitHub Actions](https://github.com/Agus27712/opencode-termux/actions)
- [Android runtime probe workflow](.github/workflows/android-runtime-probe.yml)

The next engineering milestone is to make the working device build reproducible through CI, then complete the remaining feature-level smoke tests listed above.

## Target platform

- Android ARM64 (AArch64).
- Termux / Android Bionic.
- No root.
- No PRoot, chroot, Alpine, or glibc compatibility layer.

## License

License and third-party notices will be finalized after the implementation strategy and reused components are audited. OpenCode and its dependencies retain their respective licenses.
