OpenCode Termux

Native Android/Termux port and packaging project for the OpenCode CLI.

Independent community project. Not affiliated with, endorsed by, or maintained by the OpenCode team.

Current status

An Android ARM64 opencode2 build based on OpenCode v2.4.5 has been published and confirmed running on a maintainer's Termux device. It targets Android Bionic without PRoot or a glibc userspace.

Latest published build: opencode2-v2.4.5-android-10. opencode2 is intentionally separate from opencode and does not replace an existing installation.

Device validation status

On 2026-12-07, the maintainer confirmed on-device that opencode2 --version reports v2.4.5 and the interactive TUI launches and works in Termux. This is a maintainer-reported check on that device, not a compatibility guarantee across Android/Termux versions or a claim that every feature has been exhaustively tested.

Still to validate more broadly:

Installation and upgrade in a clean Termux environment.

Provider authentication and real agent requests.

Project file read/write and editing workflows.

Recursive filesystem watching.

PTY-backed shell/tool execution, terminal resize, and clean process exit.

CI build success and the reported device check are distinct: the former validates configured build steps; the latter confirms the reported interactive use on one device.

Install or update in Termux

No Bun installation is required on Termux (opencode2 embeds the Android Bun runtime and Bionic OpenTUI library). On a fresh Termux install, ensure curl is available (pkg install -y curl if needed), then run:

curl -fsSL https://raw.githubusercontent.com/Agus27712/opencode-termux/main/install-termux.sh | bash

The script automatically fetches the latest release, installs unzip/coreutils if missing, verifies the SHA-256 checksum, installs opencode2 to $PREFIX/bin/opencode2, and updates PATH if necessary. Re-run the same command to update to newer releases.

Run in Termux

For an existing working installation:

opencode2 --version
opencode2

Automatic upstream release builds

The OpenCode Android ARM64 Bionic build workflow polls the stable Releases API for anomalyco/opencode hourly. It resolves the exact upstream release tag and commit, rejects draft/prerelease tags, skips versions with an existing Android release, and builds from that pinned revision before publishing after configured build and ELF checks pass. It can also be run manually for an exact stable tag (or with a blank tag for latest stable).

Project goals

Run OpenCode directly in Termux on Android ARM64 (AArch64/Bionic).

Avoid PRoot, chroot, root access, and a required glibc userspace.

Keep Android-specific changes isolated from upstream OpenCode.

Build reproducible artifacts with GitHub Actions.

Validate native runtime behavior on a real Termux device.

Upstream and technical references

OpenCode upstream

Termux reference implementation

Pure-Bionic implementation prior art (archived)

Project notes:

Technical Audit

Implementation Plan

Stage 1 Compatibility Spike

Build and diagnostics

The repository maintains one production build/release workflow and an optional Android runtime-probe workflow. Exploratory preflight and OpenTUI spike workflows were removed after their relevant checks were incorporated or superseded.

GitHub Actions

OpenCode Android ARM64 build

Android runtime probe

Target platform

Android ARM64 (AArch64).

Termux / Android Bionic.

No root.

No PRoot, chroot, Alpine, or glibc compatibility layer.

License

License and third-party notices will be finalized after the implementation strategy and reused components are audited. OpenCode and its dependencies retain their respective licenses.
