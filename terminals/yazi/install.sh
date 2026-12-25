#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
TARGET="$HOME/.config/yazi"

echo "=== Install Yazi config ==="
mkdir -p "$TARGET"
for name in yazi.toml keymap.toml theme.toml init.lua; do
  ln -sfn "$DIR/config/$name" "$TARGET/$name"
  echo "  $TARGET/$name -> terminals/yazi/config/$name"
done

# Local plugin shipped with this template (not managed by `ya pkg`).
mkdir -p "$TARGET/plugins"
rm -rf "$TARGET/plugins/xlsx-preview.yazi"
ln -sfn "$DIR/plugins/xlsx-preview.yazi" "$TARGET/plugins/xlsx-preview.yazi"
echo "  $TARGET/plugins/xlsx-preview.yazi -> terminals/yazi/plugins/xlsx-preview.yazi"

if ! command -v yazi >/dev/null 2>&1; then
  echo "yazi not found in PATH. Install Brewfile dependencies first." >&2
  exit 1
fi

echo "Done. Launch yazi from the shell or with <leader>y / <leader>Y in Neovim."
