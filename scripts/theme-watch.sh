#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
BIN="$HOME/.local/bin/theme-watch"
SRC="$DIR/theme-watch.swift"
if [[ ! -x "$BIN" || "$SRC" -nt "$BIN" ]]; then
  mkdir -p "$HOME/.local/bin"
  /usr/bin/swiftc -O "$SRC" -o "$BIN.tmp"
  mv "$BIN.tmp" "$BIN"
  chmod +x "$BIN"
fi
exec "$BIN" "$DIR/theme-mode.py"
