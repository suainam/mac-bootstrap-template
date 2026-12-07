#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/rex"

if ! command -v rex >/dev/null 2>&1; then
    echo "Rex CLI not found; install Rex before linking its config." >&2
    exit 1
fi
if [[ -n "${REX_CONFIG:-}" ]]; then
    echo "REX_CONFIG overrides the default path. Unset it before running this installer." >&2
    exit 1
fi

mkdir -p "$CONFIG_DIR"
for file in init.lua keys.lua theme.lua; do
    target="$CONFIG_DIR/$file"
    if [[ -e "$target" && ! -L "$target" ]]; then
        echo "Refusing to replace non-symlink config: $target" >&2
        exit 1
    fi
done

ln -sfn "$DIR/init.lua" "$CONFIG_DIR/init.lua"
ln -sfn "$DIR/keys.lua" "$CONFIG_DIR/keys.lua"
ln -sfn "$DIR/theme.lua" "$CONFIG_DIR/theme.lua"

rex config check "$CONFIG_DIR/init.lua"
rex config reload
rex keymap
