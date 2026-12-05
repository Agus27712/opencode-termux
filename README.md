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
- Android/Termux reference implementation: https://github.com/guysoft/opencode-termux

The reference implementation demonstrates that Android support involves more than downloading the official Linux ARM64 binary: the runtime, native libraries, terminal UI, and Android seccomp behavior must be handled explicitly. We will audit and reuse proven approaches where their licenses and compatibility permit, rather than rebuilding the entire toolchain without evidence.

## Current status

**Initial setup and research phase.** No Android binary is published yet. Build support and device compatibility are not claimed until verified by CI and real-device tests.

## Planned milestones

1. Audit upstream OpenCode and the existing Termux port.
2. Select a maintainable runtime/build strategy and pin source revisions.
3. Implement the smallest required Android-specific patches and packaging scripts.
4. Add GitHub Actions for reproducible ARM64 builds and artifact checks.
5. Test on real Termux devices and publish versioned releases with checksums.

## Requirements (target)

- Termux on Android ARM64 (`aarch64`).
- No root and no PRoot.
- Termux/Bionic native runtime.

Exact Android API level and package dependencies will be documented after compatibility testing.

## License

License and third-party notices will be finalized after the implementation strategy and reused components are audited. OpenCode and its dependencies retain their respective licenses.
