#!/usr/bin/env python3
"""Unified day/night switch for Rex, Yazi, Neovim, and DuckDB previews.

Usage: theme-mode [auto|dark|light|toggle|watch|status]

Preference is stored in ~/.config/theme-mode-pref (auto|dark|light).
Resolved mode (light|dark) is written to ~/.config/theme-mode so Neovim can
watch it; Yazi follows the terminal background (press F5 to reload if needed),
and Rex terminal blocks get the matching Catppuccin Mocha/Latte palette.

`theme-mode watch` is run by the LaunchAgent and follows macOS appearance
changes while the preference is `auto`.
"""
import json
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

STATE = Path.home() / ".config" / "theme-mode"
PREF = Path.home() / ".config" / "theme-mode-pref"
REX = shutil.which("rex") or str(Path.home() / ".local/bin" / "rex")
REX = REX if os.path.exists(REX) else "rex"


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def system_mode():
    r = run(["defaults", "read", "-g", "AppleInterfaceStyle"])
    return "dark" if r.returncode == 0 and "Dark" in r.stdout else "light"


def read_pref():
    try:
        v = PREF.read_text().strip().splitlines()[0]
        if v in ("auto", "dark", "light"):
            return v
    except Exception:
        pass
    return "auto"


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def resolved_mode(pref=None):
    pref = pref or read_pref()
    return system_mode() if pref == "auto" else pref


def read_state():
    try:
        v = STATE.read_text().strip().splitlines()[0]
        if v in ("light", "dark"):
            return v
    except Exception:
        pass
    return None


def rex_json(args):
    r = run([REX, *args, "--json"])
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout)
    except Exception:
        return None


def apply_rex(mode):
    applied = 0
    data = rex_json(["ls"])
    sessions = (data or {}).get("sessions", [])
    for s in sessions:
        sid = s.get("session_id")
        if not sid:
            continue
        blocks = rex_json(["block", "ls", "-s", sid]) or {}
        for b in blocks.get("blocks", []):
            if b.get("creator_name") != "com.superlogical.terminal":
                continue
            bid = b.get("block_id")
            if not bid:
                continue
            r = run([REX, "do", "-b", bid, "apply_catppuccin", f"mode={mode}"])
            if r.returncode == 0:
                applied += 1
    clients = rex_json(["client", "ls"]) or {}
    for c in clients.get("clients", []):
        info = c.get("info", {})
        cid = c.get("client_id")
        if not cid or info.get("platform") != "macos":
            continue
        run([REX, "-C", cid, "do", "client.appearance.switch_mode", f"mode={mode}"])
    return applied


def apply_resolved(mode):
    write_text(STATE, mode + "\n")
    applied = apply_rex(mode)
    print(f"theme: {mode} (state: {STATE}, rex blocks updated: {applied})", flush=True)


def sync_if_needed():
    pref = read_pref()
    if pref != "auto":
        return
    want = system_mode()
    if read_state() != want:
        apply_resolved(want)


def watch():
    """Fallback polling watcher; macOS LaunchAgent uses theme-watch.sh instead."""
    import time

    sync_if_needed()
    while True:
        try:
            sync_if_needed()
        except Exception as e:
            print(f"theme-mode watch: {e}", file=sys.stderr, flush=True)
        time.sleep(10)

def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "toggle"
    if arg in ("-h", "--help"):
        print("Usage: theme-mode [auto|dark|light|toggle|watch|status]")
        return 0
    if arg == "sync":
        sync_if_needed()
        return 0
    if arg == "watch":
        return watch()
    if arg == "status":
        pref = read_pref()
        current = resolved_mode(pref)
        print(f"{current} (preference: {pref})")
        return 0
    if arg == "auto":
        write_text(PREF, "auto\n")
        apply_resolved(system_mode())
        return 0
    if arg == "toggle":
        current = resolved_mode()
        mode = "light" if current == "dark" else "dark"
    elif arg in ("dark", "light"):
        mode = arg
    else:
        print(f"Unknown mode: {arg}", file=sys.stderr)
        return 2
    write_text(PREF, mode + "\n")
    apply_resolved(mode)
    print("note: Neovim follows immediately; Yazi follows the terminal background (press F5 to force reload).", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
