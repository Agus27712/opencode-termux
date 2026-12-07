#!/usr/bin/env python3
"""Apply Android/Bionic Termux patches to OpenCode v2.4.2 and installed @opentui/core."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if new in text:
        print(f"already patched: {label} ({path})")
        return
    if old not in text:
        raise SystemExit(f"anchor missing for {label} in {path}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    print(f"patched: {label} ({path})")


def patch_opencode_source(root: Path) -> None:
    build_ts = root / "packages/cli/script/build.ts"
    replace_once(
        build_ts,
        '  { os: "linux", arch: "arm64" },\n',
        '  { os: "android", arch: "arm64" },\n  { os: "linux", arch: "arm64" },\n',
        "build.ts: add android-arm64 target",
    )
    replace_once(
        build_ts,
        '        contents: `export default () => require(${JSON.stringify(parcelWatcherPackage)})`,\n',
        '        contents: item.os === "android" ? "export default () => undefined" : `export default () => require(${JSON.stringify(parcelWatcherPackage)})`,\n',
        "build.ts: skip @parcel/watcher on android",
    )
    replace_once(
        build_ts,
        '    item.os === "darwin" && item.arch === "x64"\n',
        '    (item.os === "darwin" && item.arch === "x64") || item.os === "android"\n',
        "build.ts: disable iroh on android",
    )
    replace_once(
        build_ts,
        '      target: target.replace(binary, "bun") as Bun.Build.CompileTarget,\n',
        '      target: (item.os === "android" ? "bun-linux-arm64" : target.replace(binary, "bun")) as Bun.Build.CompileTarget,\n',
        "build.ts: map android compile target",
    )
    replace_once(
        build_ts,
        '      OPENCODE_LIBC: item.os === "linux" ? `\'${item.abi ?? "glibc"}\'` : "undefined",\n',
        '      OPENCODE_LIBC: item.os === "android" ? "\'bionic\'" : item.os === "linux" ? `\'${item.abi ?? "glibc"}\'` : "undefined",\n',
        "build.ts: set OPENCODE_LIBC for android",
    )
    replace_once(
        build_ts,
        '  const platform = item.os === "win32" ? "windows" : item.os\n'
        '  const name = [\n'
        '    "bun",\n'
        '    platform,\n'
        '    item.arch === "arm64" ? "aarch64" : item.arch,\n'
        '    item.abi,\n'
        '    item.avx2 === false ? "baseline" : undefined,\n'
        '  ]\n'
        '    .filter(Boolean)\n'
        '    .join("-")\n'
        '  const cache = path.join(outdir, ".bun", release)\n'
        '  const executable = path.join(cache, name, item.os === "win32" ? "bun.exe" : "bun")\n'
        '  if (await Bun.file(executable).exists()) return executable\n'
        '\n'
        '  await mkdir(cache, { recursive: true })\n'
        '  const archive = path.join(cache, `${name}.zip`)\n'
        '  const assets = await compileReleaseAssets(release)\n'
        '  const url = assets.get(`${name}.zip`)\n'
        '  if (!url) throw new Error(`Bun release ${release} does not include ${name}.zip`)\n'
        '  const sumsUrl = assets.get("SHASUMS256.txt")\n'
        '  if (!sumsUrl) throw new Error(`Bun release ${release} does not include SHASUMS256.txt`)\n'
        '  const token = process.env.GH_TOKEN ?? process.env.GITHUB_TOKEN\n'
        '  const headers = { Accept: "application/octet-stream", ...(token ? { Authorization: `Bearer ${token}` } : {}) }\n'
        '  const [response, sums] = await Promise.all([fetch(url, { headers }), fetch(sumsUrl, { headers })])\n'
        '  if (!response.ok) throw new Error(`Failed to download ${name} from Bun release ${release}: ${response.status}`)\n'
        '  if (!sums.ok) throw new Error(`Failed to download Bun release ${release} checksums: ${sums.status}`)\n'
        '  const expected = (await sums.text())\n'
        '    .split("\\n")\n'
        '    .find((line) => line.trimEnd().endsWith(`  ${name}.zip`))\n'
        '    ?.split(/\\s+/)[0]\n'
        '  if (!expected) throw new Error(`Missing checksum for ${name}.zip in Bun release ${release}`)',
        '  const platform = item.os === "win32" ? "windows" : item.os\n'
        '  const rawName = [\n'
        '    "bun",\n'
        '    platform,\n'
        '    item.arch === "arm64" ? "aarch64" : item.arch,\n'
        '    item.abi,\n'
        '    item.avx2 === false ? "baseline" : undefined,\n'
        '  ]\n'
        '    .filter(Boolean)\n'
        '    .join("-")\n'
        '  const name = item.os === "android" ? "bun-linux-aarch64-android" : rawName\n'
        '  const cache = path.join(outdir, ".bun", release)\n'
        '  const executable = path.join(cache, name, item.os === "win32" ? "bun.exe" : "bun")\n'
        '  if (await Bun.file(executable).exists()) return executable\n'
        '\n'
        '  await mkdir(cache, { recursive: true })\n'
        '  const archive = path.join(cache, `${name}.zip`)\n'
        '  const assets = await compileReleaseAssets(release)\n'
        '  const url = assets.get(`${name}.zip`)\n'
        '  if (!url) throw new Error(`Bun release ${release} does not include ${name}.zip`)\n'
        '  const sumsUrl = assets.get("SHASUMS256.txt")\n'
        '  if (!sumsUrl) throw new Error(`Bun release ${release} does not include SHASUMS256.txt`)\n'
        '  const token = process.env.GH_TOKEN ?? process.env.GITHUB_TOKEN\n'
        '  const headers = { Accept: "application/octet-stream", ...(token ? { Authorization: `Bearer ${token}` } : {}) }\n'
        '  const [response, sums] = await Promise.all([fetch(url, { headers }), fetch(sumsUrl, { headers })])\n'
        '  if (!response.ok) throw new Error(`Failed to download ${name} from Bun release ${release}: ${response.status}`)\n'
        '  if (!sums.ok) throw new Error(`Failed to download Bun release ${release} checksums: ${sums.status}`)\n'
        '  const expected = (await sums.text())\n'
        '    .split("\\n")\n'
        '    .find((line) => line.trimEnd().endsWith(`  ${name}.zip`))\n'
        '    ?.split(/\\s+/)[0]\n'
        '  if (!expected) throw new Error(`Missing checksum for ${name}.zip in Bun release ${release}`)',
        "build.ts: resolve bun-linux-aarch64-android asset",
    )

    watcher_ts = root / "packages/core/src/filesystem/watcher.ts"
    wtext = watcher_ts.read_text(encoding="utf-8")
    if 'backend: "node-recursive"' in wtext:
        print(f"already patched: watcher.ts ({watcher_ts})")
    else:
        for indent, call, fork_fn in [
            (
                "        ",
                "return subscribeDirectory(watcher(), getBackend(), input.target, input.ignore, input.publish, runFork)",
                "runFork",
            ),
            (
                "      ",
                "return subscribeDirectory(watcher(), getBackend(), input.target, input.ignore, input.publish)",
                "Effect.runFork",
            ),
        ]:
            anchor = f"{indent}{call}\n"
            if anchor in wtext:
                fallback = (
                    f'{indent}if (process.platform === "android") {{\n'
                    f'{indent}  const ignored = input.ignore.map((entry) => path.resolve(input.target, entry))\n'
                    f'{indent}  return Effect.try({{\n'
                    f'{indent}    try: () =>\n'
                    f'{indent}      watch(input.target, {{ recursive: true }}, (eventType, file) => {{\n'
                    f'{indent}        const fullPath = file ? path.resolve(input.target, file.toString()) : input.target\n'
                    f'{indent}        if (ignored.some((entry) => FSUtil.contains(entry, fullPath))) return\n'
                    f'{indent}        input.publish({{ path: fullPath, type: eventType === "rename" ? "create" : "update" }})\n'
                    f'{indent}      }}),\n'
                    f'{indent}    catch: (error) => error,\n'
                    f'{indent}  }}).pipe(\n'
                    f'{indent}    Effect.map((subscription): Subscription => {{\n'
                    f'{indent}      subscription.on("error", (error: unknown) =>\n'
                    f'{indent}        {fork_fn}(Effect.logError("watcher callback failed", {{ path: input.target, error }})),\n'
                    f'{indent}      )\n'
                    f'{indent}      return {{ unsubscribe: () => Promise.resolve(subscription.close()), backend: "node-recursive" }}\n'
                    f'{indent}    }}),\n'
                    f'{indent}    Effect.catch((error) =>\n'
                    f'{indent}      isRecord(error) && error.code === "ENOENT"\n'
                    f'{indent}        ? Effect.undefined\n'
                    f'{indent}        : Effect.logError("failed to watch directory", {{ path: input.target, error }}).pipe(Effect.as(undefined)),\n'
                    f'{indent}    ),\n'
                    f'{indent}  )\n'
                    f'{indent}}}\n'
                )
                watcher_ts.write_text(wtext.replace(anchor, fallback + anchor, 1), encoding="utf-8")
                print(f"patched: watcher.ts ({fork_fn}) ({watcher_ts})")
                break
        else:
            raise SystemExit(f"anchor missing for watcher.ts in {watcher_ts}")

    pty_ts = root / "packages/core/src/pty/pty.bun.ts"
    new_pty = '''import { dlopen } from "bun:ffi"
import { createRequire } from "node:module"
import type { Disp, Exit, Opts, Proc } from "./pty.js"

export type { Disp, Exit, Opts, Proc } from "./pty.js"

if (process.platform === "win32") {
  const library = dlopen("kernel32.dll", {
    SetConsoleCtrlHandler: { args: ["ptr", "i32"], returns: "i32" },
    GetLastError: { args: [], returns: "u32" },
  })
  try {
    // Detached servers start with Ctrl+C ignored, and ConPTY shells inherit it.
    // Clear that attribute once before spawning shells; keep registered handlers.
    if (library.symbols.SetConsoleCtrlHandler(null, 0) === 0)
      throw new Error(`Failed to enable PTY Ctrl+C handling: Windows error ${library.symbols.GetLastError()}`)
  } finally {
    library.close()
  }
}

function spawnAndroidPty(file: string, args: string[], opts: Opts): Proc {
  const dataListeners = new Set<(data: string) => void>()
  const exitListeners = new Set<(event: Exit) => void>()
  const decoder = new TextDecoder()

  const terminal = new Bun.Terminal({
    cols: opts.cols ?? 80,
    rows: opts.rows ?? 24,
    data(_term, chunk) {
      const text = decoder.decode(chunk, { stream: true })
      if (!text) return
      for (const listener of dataListeners) listener(text)
    },
  })

  const child = Bun.spawn([file, ...args], {
    terminal,
    cwd: opts.cwd,
    env: { ...process.env, ...opts.env, TERM: opts.name || "xterm-256color" },
  })

  child.exited
    .then((exitCode) => {
      const rest = decoder.decode()
      if (rest) {
        for (const listener of dataListeners) listener(rest)
      }
      for (const listener of exitListeners) listener({ exitCode })
      try {
        terminal.close()
      } catch {}
    })
    .catch(() => {
      for (const listener of exitListeners) listener({ exitCode: 1 })
    })

  return {
    pid: child.pid,
    onData(listener): Disp {
      dataListeners.add(listener)
      return { dispose: () => dataListeners.delete(listener) }
    },
    onExit(listener): Disp {
      exitListeners.add(listener)
      return { dispose: () => exitListeners.delete(listener) }
    },
    write(data) {
      terminal.write(data)
    },
    resize(cols, rows) {
      terminal.resize(cols, rows)
    },
    kill(signal) {
      try {
        child.kill(signal as any)
      } catch {}
    },
  }
}

const require = createRequire(import.meta.url)

function spawnPty(file: string, args: string[], opts: Opts): Proc {
  if (process.platform === "android") {
    return spawnAndroidPty(file, args, opts)
  }
  const { spawn } = require("bun-pty") as typeof import("bun-pty")
  const pty = spawn(file, args, opts)
  return {
    pid: pty.pid,
    onData(listener) {
      return pty.onData(listener)
    },
    onExit(listener) {
      return pty.onExit(listener)
    },
    write(data) {
      pty.write(data)
    },
    resize(cols, rows) {
      pty.resize(cols, rows)
    },
    kill(signal) {
      pty.kill(signal)
    },
  }
}

export { spawnPty as spawn }
'''
    pty_ts.write_text(new_pty, encoding="utf-8")
    print(f"patched: pty.bun.ts Bun.Terminal android adapter ({pty_ts})")


def patch_opentui_node_modules(root: Path, libopentui_so: Path) -> None:
    if not libopentui_so.is_file():
        raise SystemExit(f"missing Bionic libopentui.so: {libopentui_so}")

    replaced_so = 0
    for so_path in root.rglob("libopentui.so"):
        if "core-linux-arm64" in str(so_path) and "musl" not in str(so_path):
            shutil.copy2(libopentui_so, so_path)
            replaced_so += 1
            print(f"replaced Bionic libopentui.so: {so_path}")
    if replaced_so == 0:
        raise SystemExit("no @opentui/core-linux-arm64/libopentui.so found under node_modules")

    patched_files = 0
    for js_path in root.rglob("*.js"):
        if "@opentui" not in str(js_path):
            continue
        if js_path.name != "node-assets.js" and not js_path.name.startswith("chunk-bun-"):
            continue
        text = js_path.read_text(encoding="utf-8")
        changed = False
        if 'win32: "opentui.dll"' in text and 'android: "libopentui.so"' not in text:
            text = text.replace('win32: "opentui.dll"', 'win32: "opentui.dll",\n  android: "libopentui.so"', 1)
            changed = True
        if 'if (process.platform === "darwin") {' in text and 'if (process.platform === "android") {' not in text:
            text = text.replace(
                'if (process.platform === "darwin") {',
                'if (process.platform === "android") {\n    return (await import("@opentui/core-linux-arm64")).default;\n  }\n  if (process.platform === "darwin") {',
                1,
            )
            changed = True
        unsafe_block = "if (pointer > BigInt(Number.MAX_SAFE_INTEGER)) {\n    throw new Error(POINTER_UNSAFE);\n  }"
        if unsafe_block in text:
            text = text.replace(
                unsafe_block,
                "if (pointer > BigInt(Number.MAX_SAFE_INTEGER)) {\n    return pointer;\n  }",
                1,
            )
            changed = True
        if changed:
            js_path.write_text(text, encoding="utf-8")
            patched_files += 1
            print(f"patched @opentui loader/FFI: {js_path}")

    if patched_files == 0:
        raise SystemExit("no @opentui/core loader files matched for patching")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--opencode-dir", required=True, type=Path)
    parser.add_argument("--libopentui", required=True, type=Path)
    parser.add_argument("--phase", choices=("all", "source", "node_modules"), default="all")
    args = parser.parse_args()

    if args.phase in ("all", "source"):
        patch_opencode_source(args.opencode_dir)
    if args.phase in ("all", "node_modules"):
        patch_opentui_node_modules(args.opencode_dir, args.libopentui)


if __name__ == "__main__":
    main()
