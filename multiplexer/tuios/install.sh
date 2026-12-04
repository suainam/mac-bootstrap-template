#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
TUIOS_DIR="$HOME/Library/Application Support/tuios"

echo "=== Installing tuios (if missing) ==="
if ! command -v tuios &> /dev/null; then
    if command -v brew &> /dev/null; then
        brew install tuios
    else
        echo "Homebrew not found. Please install tuios manually: https://tuios.dev/" >&2
        exit 1
    fi
else
    echo "  tuios is already installed."
fi

echo "=== Linking config.toml ==="
mkdir -p "$TUIOS_DIR"
ln -sf "$DIR/config.toml" "$TUIOS_DIR/config.toml"
echo "  $TUIOS_DIR/config.toml -> tuios/config.toml"

echo "=== Ensuring herdr-nvim plugin ==="
# tuios reads herdr's plugins.json directly, so the plugin may already be
# discoverable from the herdr registry. A tuios-managed install is preferred
# so the plugin survives a future herdr removal.
if tuios plugins list 2>/dev/null | grep -q "chmarax.herdr-nvim"; then
    if tuios plugins list 2>/dev/null | grep "chmarax.herdr-nvim" | grep -q "managed"; then
        echo "  plugin is tuios-managed."
    else
        echo "  plugin found via herdr registry; trying tuios-managed install..."
        if ! tuios plugins install chmarax/herdr-nvim --yes 2>/dev/null; then
            echo "  git install unavailable (registry shadowing in tuios <=0.13.3);"
            echo "  keeping herdr-registry copy. Re-run after uninstalling herdr."
        fi
    fi
else
    tuios plugins install chmarax/herdr-nvim --yes || echo "  plugin install failed; install manually: tuios plugins install chmarax/herdr-nvim"
fi

echo "Done. Start tuios with 'tuios'."
