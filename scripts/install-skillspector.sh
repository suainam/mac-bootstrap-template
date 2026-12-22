#!/usr/bin/env bash
set -euo pipefail

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required to install NVIDIA SkillSpector." >&2
  exit 1
fi

if command -v skillspector >/dev/null 2>&1; then
  version="$(skillspector --version 2>/dev/null || true)"
  if [ "$version" = "SkillSpector v2.14.0" ]; then
    echo "$version"
    exit 0
  fi
fi

uv tool install --python 3.13 --force skillspector==2.14.0
skillspector --version
