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

**Stage 0 preflight passed; Stage 1 runtime validation is next.** The preflight pinned OpenCode v2.4.2, resolved its dependency versions, and verified the official Bun Android/aarch64 asset checksum. Source inspection identified the Android CLI target, Bionic OpenTUI, watcher, and PTY work still required.

A separate workflow packages the verified official Bun Android runtime with device-side probes. The baseline probe tests runtime identity, filesystem operations, symlink support, subprocess spawning, and filesystem watching. The PTY probe tests Bun.Terminal creation, interactive shell input/output, terminal resize, and shell exit on a real Android/Termux device.

No OpenCode Android binary is published yet. Passing the preflight or runtime probe does not by itself prove the OpenCode CLI works on Termux.

- [Successful preflight run](https://github.com/Agus27712/opencode-termux/actions/runs/47489664041)
- [Android runtime probe workflow](.github/workflows/android-runtime-probe.yml)

## Next steps

1. Run **Android runtime probe package** from GitHub Actions and download its artifact.
2. Execute both probes inside Termux on an ARM64 Android device; share `runtime-probe-result.json` and `pty-probe-result.json`.
3. Use the measured runtime behavior to implement the minimal Android target and native dependency patches.
4. Build and smoke-test OpenTUI, watcher, PTY, then the full CLI.

## Requirements (target)

- Termux on Android ARM64 (aarch64).
- No root and no PRoot.
- Termux/Bionic native runtime.

## License

License and third-party notices will be finalized after the implementation strategy and reused components are audited. OpenCode and its dependencies retain their respective licenses.
