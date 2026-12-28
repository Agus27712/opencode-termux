#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

REPO="Agus27712/opencode-termux"
API_URL="https://api.github.com/repos/${REPO}/releases"
TERMUX_BIN="/data/data/com.termux/files/usr/bin"
INSTALL_DIR="${PREFIX:-/data/data/com.termux/files/usr}/bin"
if [ ! -d "$INSTALL_DIR" ] && [ -d "$TERMUX_BIN" ]; then
  INSTALL_DIR="$TERMUX_BIN"
fi

info() { printf '\n[opencode2] %s\n' "$*"; }
fail() { printf '\nERROR: %s\n' "$*" >&2; exit 1; }

[ "$(uname -m)" = "aarch64" ] || fail "Installer ini hanya untuk Android ARM64 (aarch64)."

for cmd in curl unzip sha256sum; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    if command -v pkg >/dev/null 2>&1; then
      info "Menginstall dependency yang belum ada ($cmd)..."
      pkg install -y curl unzip coreutils
      break
    else
      fail "$cmd belum tersedia."
    fi
  fi
done

TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/opencode2-install.XXXXXX")"
trap 'rm -rf "$TMP_DIR"' EXIT

info "Mencari rilis terbaru opencode2 di GitHub..."
RELEASES_JSON="$TMP_DIR/releases.json"
curl -fsSL --retry 3 -H "Accept: application/vnd.github+json" "${API_URL}?per_page=10" -o "$RELEASES_JSON"

URLS="$(python3 - "$RELEASES_JSON" <<'PY' 2>/dev/null || true
import json, re, sys
releases = json.load(open(sys.argv[1]))
for rel in releases:
    if rel.get("draft"):
        continue
    assets = {a["name"]: a["browser_download_url"] for a in rel.get("assets", [])}
    zips = [n for n in assets if re.match(r"^opencode2-.*-android-aarch64-source\.zip$", n)]
    if zips and "SHA256SUMS" in assets:
        z = zips[0]
        print(rel["tag_name"])
        print(z)
        print(assets[z])
        print(assets["SHA256SUMS"])
        sys.exit(0)
sys.exit(1)
PY
)"

if [ -z "$URLS" ]; then
  TAG="$(grep -oE '"tag_name":[[:space:]]*"opencode2-[^"]+"' "$RELEASES_JSON" | head -n1 | cut -d'"' -f4 || true)"
  [ -n "$TAG" ] || fail "Belum ada rilis opencode2-*-android-aarch64-source.zip di GitHub Releases."
  ASSET="$(grep -oE '"name":[[:space:]]*"opencode2-[^"]*-android-aarch64-source\.zip"' "$RELEASES_JSON" | head -n1 | cut -d'"' -f4 || true)"
  [ -n "$ASSET" ] || fail "Asset ZIP opencode2 tidak ditemukan di rilis $TAG."
  ZIP_URL="https://github.com/${REPO}/releases/download/${TAG}/${ASSET}"
  SUM_URL="https://github.com/${REPO}/releases/download/${TAG}/SHA256SUMS"
else
  TAG="$(printf '%s\n' "$URLS" | sed -n '1p')"
  ASSET="$(printf '%s\n' "$URLS" | sed -n '2p')"
  ZIP_URL="$(printf '%s\n' "$URLS" | sed -n '3p')"
  SUM_URL="$(printf '%s\n' "$URLS" | sed -n '4p')"
fi

# Check the installed binary before downloading any release asset.
REPO_VERSION="${TAG#opencode2-v}"
REPO_VERSION="${REPO_VERSION%%-*}"
INSTALLED_BIN="$(command -v opencode2 || true)"
if [ -z "$INSTALLED_BIN" ] && [ -x "$INSTALL_DIR/opencode2" ]; then
  INSTALLED_BIN="$INSTALL_DIR/opencode2"
fi
# Existing manual installs may live outside PATH in ~/.opencode/bin.
if [ -z "$INSTALLED_BIN" ] && [ -x "$HOME/.opencode/bin/opencode2" ]; then
  INSTALLED_BIN="$HOME/.opencode/bin/opencode2"
fi

if [ -n "$INSTALLED_BIN" ] && [[ "$REPO_VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  INSTALLED_OUTPUT="$("$INSTALLED_BIN" --version 2>/dev/null || true)"
  INSTALLED_VERSION="$(printf '%s\n' "$INSTALLED_OUTPUT" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -n1 || true)"
  if [ -n "$INSTALLED_VERSION" ] && [ "$INSTALLED_VERSION" = "$REPO_VERSION" ]; then
    info "opencode2 versi $INSTALLED_VERSION sudah sama dengan rilis repo. Skip sebelum download asset."
    exit 0
  fi
  if [ -n "$INSTALLED_VERSION" ]; then
    info "Versi terpasang: $INSTALLED_VERSION | versi repo: $REPO_VERSION. Melanjutkan update."
  else
    info "Tidak bisa membaca versi opencode2 yang terpasang. Melanjutkan instalasi."
  fi
fi

info "Mengunduh ${ASSET} (${TAG})..."
curl -fL --retry 3 "$ZIP_URL" -o "$TMP_DIR/$ASSET"
curl -fL --retry 3 "$SUM_URL" -o "$TMP_DIR/SHA256SUMS"

info "Memverifikasi SHA-256..."
(cd "$TMP_DIR" && grep -F "  $ASSET" SHA256SUMS | sha256sum -c -) || fail "Checksum SHA-256 tidak cocok."

info "Memasang ke ${INSTALL_DIR}/opencode2..."
mkdir -p "$TMP_DIR/extracted" "$INSTALL_DIR"
unzip -q "$TMP_DIR/$ASSET" -d "$TMP_DIR/extracted"
[ -s "$TMP_DIR/extracted/bin/opencode2" ] || fail "Binary bin/opencode2 tidak ditemukan di dalam arsip."

install -m 0755 "$TMP_DIR/extracted/bin/opencode2" "$INSTALL_DIR/opencode2.tmp"
mv -f "$TMP_DIR/extracted/bin/opencode2" "$INSTALL_DIR/opencode2" 2>/dev/null || mv -f "$INSTALL_DIR/opencode2.tmp" "$INSTALL_DIR/opencode2"
rm -f "$INSTALL_DIR/opencode2.tmp"

case ":$PATH:" in
  *":$INSTALL_DIR:"*) ;;
  *)
    for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
      if [ -f "$rc" ] && ! grep -Fq "$INSTALL_DIR" "$rc"; then
        printf '\nexport PATH="%s:$PATH"\n' "$INSTALL_DIR" >> "$rc"
      fi
    done
    export PATH="$INSTALL_DIR:$PATH"
    info "Menambahkan $INSTALL_DIR ke PATH (~/.bashrc / ~/.zshrc)."
    ;;
esac

hash -r 2>/dev/null || true
info "Selesai! Versi terpasang: $("$INSTALL_DIR/opencode2" --version)"
info "Sekarang kamu bisa jalankan 'opencode2' dari direktori mana saja."