#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/rex"
INIT="$CONFIG_DIR/init.lua"

if ! command -v rex >/dev/null 2>&1; then
    echo "Rex CLI not found; install Rex before linking its config." >&2
    exit 1
fi
if [[ -n "${REX_CONFIG:-}" ]]; then
    echo "REX_CONFIG overrides the default path. Unset it before running this installer." >&2
    exit 1
fi

# Layout: the template init.lua is linked as base.lua (it keeps its own name so it
# still works as a standalone config); ~/.config/rex/init.lua is a local file that
# requires it, so tools appending to init.lua (e.g. `leaf rex install`) never write
# into this repository.
mkdir -p "$CONFIG_DIR"
for file in base.lua keys.lua theme.lua; do
    target="$CONFIG_DIR/$file"
    if [[ -e "$target" && ! -L "$target" ]]; then
        echo "Refusing to replace non-symlink config: $target" >&2
        exit 1
    fi
done

# Migrate the old layout, where init.lua itself linked into the template.
if [[ -L "$INIT" ]]; then
    if [[ "$(readlink "$INIT")" != "$DIR/init.lua" ]]; then
        echo "Refusing to replace foreign symlink: $INIT -> $(readlink "$INIT")" >&2
        exit 1
    fi
    if grep -q '>>> leaf >>>' "$DIR/init.lua"; then
        echo "Template init.lua holds a leaf block; run 'leaf rex uninstall' first." >&2
        exit 1
    fi
    rm "$INIT"
fi

ln -sfn "$DIR/init.lua" "$CONFIG_DIR/base.lua"
ln -sfn "$DIR/keys.lua" "$CONFIG_DIR/keys.lua"
ln -sfn "$DIR/theme.lua" "$CONFIG_DIR/theme.lua"

if [[ ! -e "$INIT" ]]; then
    printf '%s\n' '-- Local Rex entry; machine-specific config goes below.' 'require("base")' > "$INIT"
elif ! grep -qF 'require("base")' "$INIT"; then
    echo "Warning: $INIT does not require(\"base\"); template config is not loaded." >&2
fi

rex config check "$INIT"
rex config reload
rex keymap
