#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

REPO="Agus27712/opencode-termux"
TAG="android-v2.4.2-experimental-4"
ASSET="opencode2-v2.4.2-android-aarch64-experimental.zip"
BASE_URL="https://github.com/${REPO}/releases/download/${TAG}"
INSTALL_DIR="${PREFIX:-$HOME/.local}/bin"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

info() { printf '\n[OpenCode Termux] %s\n' "$*"; }
fail() { printf '\nERROR: %s\n' "$*" >&2; exit 1; }

[ "$(uname -m)" = "aarch64" ] || fail "Build ini hanya untuk Android ARM64/aarch64."
command -v curl >/dev/null 2>&1 || fail "curl belum tersedia. Jalankan: pkg install curl"
command -v unzip >/dev/null 2>&1 || fail "unzip belum tersedia. Jalankan: pkg install unzip"
command -v sha256sum >/dev/null 2>&1 || fail "sha256sum tidak tersedia."

info "Mengunduh OpenCode Android ARM64..."
curl -fL --retry 3 "$BASE_URL/$ASSET" -o "$TMP_DIR/$ASSET"
curl -fL --retry 3 "$BASE_URL/SHA256SUMS" -o "$TMP_DIR/SHA256SUMS"

info "Memverifikasi SHA-256..."
(cd "$TMP_DIR" && grep -F "  $ASSET" SHA256SUMS | sha256sum -c -) || fail "Checksum tidak cocok."

info "Mengekstrak paket..."
mkdir -p "$TMP_DIR/extracted"
unzip -q "$TMP_DIR/$ASSET" -d "$TMP_DIR/extracted"
[ -s "$TMP_DIR/extracted/bin/opencode2" ] || fail "Binary opencode2 tidak ditemukan di paket."

mkdir -p "$INSTALL_DIR"
install -m 0755 "$TMP_DIR/extracted/bin/opencode2" "$INSTALL_DIR/opencode2"

case ":$PATH:" in
  *":$INSTALL_DIR:"*) ;;
  *) info "Tambahkan direktori ini ke PATH: $INSTALL_DIR" ;;
esac

info "Instalasi selesai: $INSTALL_DIR/opencode2"
info "Menjalankan OpenCode..."
rm -rf "$TMP_DIR"
trap - EXIT
exec "$INSTALL_DIR/opencode2" "$@"
