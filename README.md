# OpenCode Termux

Native Android/Termux packaging and build experiments for the OpenCode CLI.

> This is an independent community project. It is not affiliated with, endorsed by, or maintained by the OpenCode team.

## Project goals

- Run OpenCode directly in Termux on Android ARM64 (AArch64/Bionic).
- Avoid PRoot, chroot, and a required glibc userspace where feasible.
- Keep changes isolated from upstream OpenCode and document every Android-specific patch.
- Build reproducible artifacts with GitHub Actions.
- Verify installation, startup, TUI, provider configuration, and basic agent workflows on real Termux devices.

## Upstream

- OpenCode: https://github.com/anomalyco/opencode
- Termux reference: https://github.com/guysoft/opencode-termux
- Pure-Bionic implementation prior art: https://github.com/Astreele/opencode-android (archived)

See [Technical Audit](docs/technical-audit.md), [Implementation Plan](docs/implementation-plan.md), and [Stage 1 Compatibility Spike](docs/stage-1-compatibility-spike.md).

## Current status

**Stage 0 preflight passed; Stage 1 compatibility analysis in progress.** The preflight pinned OpenCode v2.4.2 to commit fc31a485317970bcf6be7b431a9830aaef875731, resolved its dependency versions, and verified the official Bun Android/aarch64 asset checksum.

The source-level compatibility review found that upstream currently has no Android CLI target, no Bionic Parcel watcher package, and no Android persistent-PTY resolver. OpenTUI also still requires a Bionic-native build/load path.

No Android binary is published yet. A successful preflight is not a successful build, and device compatibility is not claimed until a native Termux smoke test passes.

[View the successful preflight run](https://github.com/Agus27712/opencode-termux/actions/runs/47489664041).

## Planned milestones

1. ~~Complete upstream version and Android asset preflight.~~
2. Probe the official Bun Android runtime and rebase the minimal Android CLI target patch.
3. Build and validate Bionic OpenTUI, watcher, and PTY support.
4. Build the CLI in GitHub Actions; validate ELF dependencies, package layout, and checksums.
5. Test on a real Termux ARM64 device before publishing a release.

## Requirements (target)

- Termux on Android ARM64 (aarch64).
- No root and no PRoot.
- Termux/Bionic native runtime.

Exact Android API level and package dependencies will be documented after compatibility testing.

## License

License and third-party notices will be finalized after the implementation strategy and reused components are audited. OpenCode and its dependencies retain their respective licenses.
