#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
TEMPLATE_DIR="$(cd "$DIR/../.." && pwd)"
PARENT_DIR="$(cd "$TEMPLATE_DIR/.." && pwd)"
CONFIG_SOURCE="$DIR/config.toml"
PRIVATE_SOURCE=""

if [[ -n "${MAC_BOOTSTRAP_PRIVATE_DIR:-}" && -f "$MAC_BOOTSTRAP_PRIVATE_DIR/worktrunk/config.toml" ]]; then
    PRIVATE_SOURCE="$MAC_BOOTSTRAP_PRIVATE_DIR/worktrunk/config.toml"
elif [[ -f "$PARENT_DIR/private/worktrunk/config.toml" ]]; then
    PRIVATE_SOURCE="$PARENT_DIR/private/worktrunk/config.toml"
elif [[ -f "$TEMPLATE_DIR/private/worktrunk/config.toml" ]]; then
    PRIVATE_SOURCE="$TEMPLATE_DIR/private/worktrunk/config.toml"
fi

if [[ -n "$PRIVATE_SOURCE" ]]; then
    CONFIG_SOURCE="$PRIVATE_SOURCE"
fi

if ! command -v wt >/dev/null 2>&1; then
    echo "Worktrunk CLI not found; install it with: brew install worktrunk" >&2
    exit 1
fi

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/worktrunk"
TARGET="$CONFIG_DIR/config.toml"
if [[ -e "$TARGET" && ! -L "$TARGET" ]]; then
    echo "Refusing to replace non-symlink config: $TARGET" >&2
    exit 1
fi

mkdir -p "$CONFIG_DIR"
ln -sfn "$CONFIG_SOURCE" "$TARGET"
wt config show --format=json >/dev/null
printf 'Linked Worktrunk config to %s\n' "$TARGET"
