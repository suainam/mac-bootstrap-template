#!/usr/bin/env bash
set -euo pipefail

DEFAULT_VERSION="0.73.0"
DEFAULT_SHA256_0_73_0="9e2451ab3f2a41049c8fc6ff2ade97f30e37f0bdbfe28945c9fd8a85378f5035"

VERSION="${CUA_DRIVER_VERSION:-$DEFAULT_VERSION}"
EXPECTED_SHA256="${CUA_DRIVER_SHA256:-}"
TARBALL_PATH=""
FORCE=0
INSTALL_DIR="${CUA_DRIVER_BIN_DIR:-$HOME/.local/bin}"
APP_DEST="/Applications/CuaDriver.app"

usage() {
  cat <<EOF
Usage: install-cua-driver.sh [options]

Install CuaDriver.app into /Applications and symlink cua-driver into ~/.local/bin.

Options:
  --force              Reinstall even if cua-driver is already installed
  --tarball <path>     Use a locally downloaded cua-driver-rs-*.tar.gz
  --version <ver>      Release version to install (default: $DEFAULT_VERSION)
  --sha256 <hash>      Expected SHA256 for the tarball
  -h, --help           Show this help

Environment:
  CUA_DRIVER_VERSION   Override release version (default: $DEFAULT_VERSION)
  CUA_DRIVER_SHA256    Override expected SHA256
  CUA_DRIVER_BIN_DIR   Override symlink directory (default: ~/.local/bin)
EOF
  exit 0
}

while [ $# -gt 0 ]; do
  case "$1" in
    --force) FORCE=1 ;;
    --tarball)
      [ $# -ge 2 ] || { echo "Missing value for --tarball" >&2; exit 1; }
      TARBALL_PATH="$2"
      shift
      ;;
    --version)
      [ $# -ge 2 ] || { echo "Missing value for --version" >&2; exit 1; }
      VERSION="$2"
      shift
      ;;
    --sha256)
      [ $# -ge 2 ] || { echo "Missing value for --sha256" >&2; exit 1; }
      EXPECTED_SHA256="$2"
      shift
      ;;
    -h|--help) usage ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
  shift
done

if [ "$(uname -s)" != "Darwin" ]; then
  echo "cua-driver installer is macOS-only (detected $(uname -s))." >&2
  exit 1
fi

if [ -z "$EXPECTED_SHA256" ] && [ "$VERSION" = "$DEFAULT_VERSION" ]; then
  EXPECTED_SHA256="$DEFAULT_SHA256_0_73_0"
fi

if [ "$FORCE" -eq 0 ] && [ -x "$APP_DEST/Contents/MacOS/cua-driver" ] && [ -L "$INSTALL_DIR/cua-driver" ]; then
  if "$INSTALL_DIR/cua-driver" --version >/dev/null 2>&1; then
    "$INSTALL_DIR/cua-driver" --version
    exit 0
  fi
fi

rm -rf "$HOME/.cua-driver/packages/.install.lock.d"

WORK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/cua-driver-install.XXXXXX")"
trap 'rm -rf "$WORK_DIR"' EXIT

if [ -z "$TARBALL_PATH" ]; then
  CACHE_DIR="${TMPDIR:-/tmp}/cua-driver-install"
  mkdir -p "$CACHE_DIR"
  TARBALL_PATH="$CACHE_DIR/cua-driver-rs-${VERSION}-darwin-universal.tar.gz"
  URL="https://github.com/trycua/cua/releases/download/cua-driver-rs-v${VERSION}/cua-driver-rs-${VERSION}-darwin-universal.tar.gz"
  echo "Downloading $URL ..."
  curl --http1.1 -fL -C - --retry 3 --retry-delay 2 -o "$TARBALL_PATH" "$URL"
else
  [ -f "$TARBALL_PATH" ] || { echo "Tarball not found: $TARBALL_PATH" >&2; exit 1; }
fi

if [ -n "$EXPECTED_SHA256" ]; then
  ACTUAL_SHA256="$(shasum -a 256 "$TARBALL_PATH" | awk '{print $1}')"
  if [ "$ACTUAL_SHA256" != "$EXPECTED_SHA256" ]; then
    echo "SHA256 mismatch for $TARBALL_PATH" >&2
    echo "  expected: $EXPECTED_SHA256" >&2
    echo "  actual:   $ACTUAL_SHA256" >&2
    exit 1
  fi
else
  echo "Warning: no SHA256 specified for version $VERSION; skipping checksum verification." >&2
fi

EXTRACT_DIR="$WORK_DIR/extract"
mkdir -p "$EXTRACT_DIR"
tar -xzf "$TARBALL_PATH" -C "$EXTRACT_DIR"

APP_SRC="$(find "$EXTRACT_DIR" -maxdepth 4 -type d -name "CuaDriver.app" | head -n 1)"
if [ -z "$APP_SRC" ] || [ ! -d "$APP_SRC" ]; then
  echo "CuaDriver.app not found inside $TARBALL_PATH" >&2
  exit 1
fi

rm -rf "$APP_DEST"
cp -R "$APP_SRC" "$APP_DEST"
codesign --verify --deep --strict "$APP_DEST"

mkdir -p "$INSTALL_DIR"
ln -sf "$APP_DEST/Contents/MacOS/cua-driver" "$INSTALL_DIR/cua-driver"
"$INSTALL_DIR/cua-driver" --version

cat <<EOF

Next steps:
1. Open System Settings -> Privacy & Security -> Accessibility and Screen Recording, and enable CuaDriver.
2. Run 'make agent-apply' to register cua-driver in Antigravity MCP.
EOF
