# OpenCode Termux

Native Android/Termux port and packaging project for the OpenCode CLI.

> Independent community project. Not affiliated with, endorsed by, or maintained by the OpenCode team.

## Current status

**An Android ARM64 `opencode2` build based on OpenCode `v2.4.5` has been published and confirmed running on a maintainer's Termux device.** The build targets Android Bionic without PRoot or a glibc userspace.

Latest published build: [`opencode2-v2.4.5-android-10`](https://github.com/Agus27712/opencode-termux/releases/tag/opencode2-v2.4.5-android-10). `opencode2` is intentionally separate from `opencode` and does not replace an existing installation.

### Device validation status

On 2026-12-07, the maintainer confirmed on-device that `opencode2 --version` reports v2.4.5 and that the interactive TUI launches and works in Termux. This is a maintainer-reported check on that device, not a compatibility guarantee across Android/Termux versions or a claim that every feature has been exhaustively tested.

Still to validate more broadly:

- Installation and upgrade in a clean Termux environment.
- Provider authentication and real agent requests.
- Project file read/write and editing workflows.
- Recursive filesystem watching.
- PTY-backed shell/tool execution, terminal resize, and clean process exit.

CI build success and the reported device check are distinct: the former validates configured build steps; the latter confirms the reported interactive use on one device.

## Run in Termux

For an existing working installation:

```sh
opencode2 --version
opencode2
```

## Automatic upstream release builds

The [`OpenCode Android ARM64 Bionic build`](.github/workflows/opencode-android-build.yml) workflow polls the stable Releases API for [`anomalyco/opencode`](https://github.com/anomalyco/opencode) hourly. It resolves the exact upstream release tag and commit, rejects draft/prerelease tags, checks for an existing versioned Android release, then builds and publishes `opencode2` only after the configured Android build and ELF verification steps pass. It can also be run manually for an exact stable tag (or with a blank tag to use latest stable).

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

## Build and diagnostics

The repository keeps one production release/build workflow and one optional Android runtime-probe workflow. Exploratory preflight and OpenTUI spike workflows were removed after their relevant checks were folded into the production build or the integration was established.

- [GitHub Actions](https://github.com/Agus27712/opencode-termux/actions)
- [OpenCode Android ARM64 build](.github/workflows/opencode-android-build.yml)
- [Android runtime probe](.github/workflows/android-runtime-probe.yml)

## Target platform

- Android ARM64 (AArch64).
- Termux / Android Bionic.
- No root.
- No PRoot, chroot, Alpine, or glibc compatibility layer.

## License

License and third-party notices will be finalized after the implementation strategy and reused components are audited. OpenCode and its dependencies retain their respective licenses.
