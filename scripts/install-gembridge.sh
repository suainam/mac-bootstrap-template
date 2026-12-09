#!/usr/bin/env bash
set -euo pipefail

FORCE=0

usage() {
  cat <<EOF
Usage: install-gembridge.sh [--force]

Install or upgrade the GemBridge CLI with uv (Python 3.11+).

Options:
  --force       Upgrade an existing installation
  -h, --help    Show this help
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --force) FORCE=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
  shift
done

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required to install GemBridge." >&2
  exit 1
fi

if command -v gembridge >/dev/null 2>&1; then
  if [ "$FORCE" -eq 0 ]; then
    gembridge --version
    exit 0
  fi
  uv tool upgrade gembridge
else
  uv tool install --python 3.11 gembridge
fi
