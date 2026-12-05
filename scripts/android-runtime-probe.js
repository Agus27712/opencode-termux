import { watch } from "node:fs"
import { mkdtemp, readFile, rm, writeFile } from "node:fs/promises"
import os from "node:os"
import path from "node:path"

const report = {
  timestamp: new Date().toISOString(),
  runtime: {
    bunVersion: Bun.version,
    execPath: process.execPath,
    platform: process.platform,
    arch: process.arch,
    nodeVersion: process.versions?.node ?? null,
    osRelease: os.release(),
    tmpdir: os.tmpdir(),
    prefix: process.env.PREFIX ?? null,
    home: process.env.HOME ?? null,
  },
  checks: {},
}

async function check(name, fn) {
  try {
    report.checks[name] = await fn()
  } catch (error) {
    report.checks[name] = {
      ok: false,
      error: String(error?.stack ?? error),
    }
  }
}

const dir = await mkdtemp(path.join(os.tmpdir(), "opencode-android-probe-"))

await check("filesystem_read_write", async () => {
  const file = path.join(dir, "probe.txt")
  await writeFile(file, "termux-bionic-probe\n")
  const value = await readFile(file, "utf8")
  return { ok: value === "termux-bionic-probe\n", value }
})

await check("symlink", async () => {
  const source = path.join(dir, "source.txt")
  const link = path.join(dir, "link.txt")
  await writeFile(source, "symlink-ok")
  const { symlink, readlink } = await import("node:fs/promises")
  await symlink(source, link)
  return { ok: (await readlink(link)) === source, target: await readlink(link) }
})

await check("subprocess_spawn", async () => {
  const child = Bun.spawn(["/system/bin/sh", "-c", "printf opencode-termux-spawn-ok"], {
    stdout: "pipe",
    stderr: "pipe",
  })
  const [exitCode, stdout, stderr] = await Promise.all([
    child.exited,
    new Response(child.stdout).text(),
    new Response(child.stderr).text(),
  ])
  return { ok: exitCode === 0 && stdout === "opencode-termux-spawn-ok", exitCode, stdout, stderr }
})

await check("node_fs_watch", async () => {
  const watched = path.join(dir, "watch")
  const { mkdir } = await import("node:fs/promises")
  await mkdir(watched)
  const event = new Promise((resolve) => {
    const handle = watch(watched, (eventType, filename) => {
      handle.close()
      resolve({ eventType, filename: filename?.toString() ?? null })
    })
    setTimeout(() => {
      handle.close()
      resolve(null)
    }, 2500)
  })
  await writeFile(path.join(watched, "event.txt"), "watch")
  const result = await event
  return { ok: result !== null, event: result }
})

await rm(dir, { recursive: true, force: true }).catch(() => {})
console.log(JSON.stringify(report, null, 2))
