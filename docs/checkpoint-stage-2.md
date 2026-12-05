# Project Checkpoint — OpenCode Termux (Stage 2)

Date: 2026-12-05
Repository: https://github.com/Agus27712/opencode-termux
Target: Native OpenCode on Android Termux (no root, no PRoot, no Alpine).

## User's immediate plan

The user will open a new ChatGPT conversation, load this repository/project, and trigger continuation by sending: `hallo`.

Continue from this checkpoint. Do not restart the project or repeat completed probes. Use Bahasa Indonesia, concise step-by-step instructions, and handle one stage at a time.

## Pinned upstream baseline

- OpenCode: `v2.4.2`
- Upstream commit: `fc31a485317970bcf6be7b431a9830aaef875731`
- Stage 0 preflight: passed
- Preflight run: https://github.com/Agus27712/opencode-termux/actions/runs/47489664041
- Official Bun Android ARM64 asset: `bun-linux-aarch64-android.zip`
- Previous reproducible baseline used Bun `1.4.4`; user also has Bun `1.4.5` installed in Termux and wants to run the next probes with `1.4.5`.

## Completed runtime probe

User ran the baseline runtime probe successfully with bundled Bun 1.4.4.

Observed:
- `process.platform = "android"`
- `process.arch = "arm64"`
- filesystem read/write: pass
- symlink: pass
- subprocess spawn: pass
- basic `node:fs.watch`: pass

This does NOT prove recursive filesystem watching, OpenTUI, or PTY compatibility.

## PTY probe status

The first PTY probe run produced likely false negatives because terminal echo and output parsing contaminated the result. The probe was corrected in commit:

`4ccd3d021e74559d435a780f956bee59fe17e665`

Updated file:
- `scripts/android-pty-probe.js`

The corrected probe uses `Bun.Terminal`, disables shell echo, and tests:
1. PTY creation and TTY detection
2. Interactive shell input
3. Terminal resize to 100 columns × 40 rows
4. Shell exit status

User has not yet reported the corrected probe result. Do not mark PTY passed until the user supplies the JSON output.

## Run the PTY probe with the user's installed Bun 1.4.5

Copy `scripts/android-pty-probe.js` from the repository to Termux, then run:

```bash
bun --version
bun android-pty-probe.js
```

Expected version output: `1.4.5`.

The script prints one JSON report. Evaluate each `checks.*.ok` field separately. If it reports an error, inspect the exact output before changing implementation. Do not assume a test-harness error is a platform incompatibility.

## Stage 2 sequence

Run these compatibility spikes in order:

1. OpenTUI on Bun Android/Bionic.
2. Interactive PTY and shell session (corrected probe is pending).
3. Recursive filesystem watcher.

Only after all three have meaningful device-level results should implementation/integration work begin.

## Known Stage 1 source audit blockers

See `docs/stage-1-compatibility-spike.md`.

- CLI build target matrix has no Android target.
- Parcel watcher resolution is Linux libc-specific; Android/Bionic needs a supported binding or fallback.
- Persistent PTY resolver rejects Android; persistent PTY daemon and interactive `bun-pty` are separate compatibility issues.
- OpenTUI Bionic native library/build/load path is unverified.

## Guardrails

- Do not rebuild OpenCode from scratch.
- Do not claim a feature works based only on package resolution or workflow packaging.
- Separate source audit facts from assumptions and device test results.
- Keep Android-specific changes isolated; do not alter Linux/macOS/Windows behavior unnecessarily.
- Do not integrate or patch the upstream project until the compatibility spikes provide evidence.
- No full OpenCode build yet.
