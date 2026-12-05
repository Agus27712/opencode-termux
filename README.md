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

See [Technical Audit](docs/technical-audit.md) for the comparison and [Implementation Plan](docs/implementation-plan.md) for the proposed build stages.

## Current status

**Research and preflight stage.** The upstream audit is committed. A manual GitHub Actions workflow, `.github/workflows/android-preflight.yml`, resolves dependency versions from a pinned OpenCode tag and verifies the matching official Bun Android/aarch64 asset and checksum.

No Android binary is published yet. The preflight workflow is not a build workflow, and device compatibility is not claimed until a native Termux smoke test passes.

To run it: GitHub → Actions → Android ARM64 preflight → Run workflow. The default upstream tag is `v2.4.2`.

## Planned milestones

1. Complete upstream version and Android asset preflight.
2. Rebase the minimal Android CLI, watcher, OpenTUI, and PTY patches against the pinned upstream commit.
3. Build native dependencies and the CLI in GitHub Actions.
4. Validate ELF dependencies, package layout, and checksums.
5. Test on a real Termux ARM64 device before publishing a release.

## Requirements (target)

- Termux on Android ARM64 (`aarch64`).
- No root and no PRoot.
- Termux/Bionic native runtime.

Exact Android API level and package dependencies will be documented after compatibility testing.

## License

License and third-party notices will be finalized after the implementation strategy and reused components are audited. OpenCode and its dependencies retain their respective licenses.
