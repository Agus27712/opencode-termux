const report = {
  timestamp: new Date().toISOString(),
  runtime: {
    bunVersion: Bun.version,
    platform: process.platform,
    arch: process.arch,
    prefix: process.env.PREFIX ?? null,
  },
  checks: {},
}

const shell = process.env.PREFIX ? `${process.env.PREFIX}/bin/sh` : "/system/bin/sh"
let terminal
let child
let output = ""

const waitFor = async (needle, timeoutMs = 5000) => {
  const started = Date.now()
  while (!output.includes(needle)) {
    if (Date.now() - started > timeoutMs) {
      throw new Error(`Timed out waiting for ${JSON.stringify(needle)}; output=${JSON.stringify(output)}`)
    }
    await Bun.sleep(25)
  }
}

try {
  if (typeof Bun.Terminal !== "function") {
    throw new Error("Bun.Terminal API is not available in this runtime")
  }

  terminal = new Bun.Terminal({
    cols: 80,
    rows: 24,
    data(_terminal, data) {
      output += new TextDecoder().decode(data)
    },
  })

  child = Bun.spawn([shell, "-i"], {
    terminal,
    env: { ...process.env, TERM: "xterm-256color", PS1: "" },
  })

  // Disable terminal echo so command text cannot be mistaken for command output.
  terminal.write("stty -echo\n")
  await Bun.sleep(150)
  terminal.write("if test -t 0 && test -t 1; then printf 'OCPTY_READY=TTY\\n'; else printf 'OCPTY_READY=NOTTY\\n'; fi\n")
  await waitFor("OCPTY_READY=")
  report.checks.pty_create_and_tty = {
    ok: output.includes("OCPTY_READY=TTY"),
    shell,
    marker: output.match(/OCPTY_READY=(?:TTY|NOTTY)/)?.[0] ?? null,
  }

  terminal.resize(100, 40)
  terminal.write("read -r OPENCODE_PTY_INPUT; printf 'OCPTY_INPUT=%s\\n' \"$OPENCODE_PTY_INPUT\"; printf 'OCPTY_SIZE_BEGIN\\n'; stty size; printf 'OCPTY_SIZE_END\\n'; exit\n")
  await Bun.sleep(100)
  terminal.write("termux-pty-input-ok\n")
  await waitFor("OCPTY_SIZE_END")

  const sizeBlock = output.match(/OCPTY_SIZE_BEGIN\r?\n\s*(\d+)\s+(\d+)\s*\r?\n?OCPTY_SIZE_END/)
  report.checks.interactive_shell_input = {
    ok: output.includes("OCPTY_INPUT=termux-pty-input-ok"),
    marker: output.match(/OCPTY_INPUT=termux-pty-input-ok/)?.[0] ?? null,
  }
  report.checks.terminal_resize = {
    ok: Boolean(sizeBlock && sizeBlock[1] === "40" && sizeBlock[2] === "100"),
    reportedRows: sizeBlock ? Number(sizeBlock[1]) : null,
    reportedColumns: sizeBlock ? Number(sizeBlock[2]) : null,
    rawSizeOutput: sizeBlock?.[0] ?? null,
  }

  const exitCode = await Promise.race([
    child.exited,
    Bun.sleep(3000).then(() => {
      child.kill()
      throw new Error("PTY child did not exit after shell exit command")
    }),
  ])
  report.checks.shell_exit = { ok: exitCode === 0, exitCode }
} catch (error) {
  report.error = String(error?.stack ?? error)
  if (child) {
    try { child.kill() } catch {}
  }
} finally {
  try { terminal?.close() } catch {}
}

console.log(JSON.stringify(report, null, 2))
