## agy Computer Use (`cua-driver`)

When `cua-driver` MCP is available on macOS, use it for background desktop automation of native/Electron apps without stealing mouse focus, or for isolated browser recording (`browser_prepare`, `set_agent_cursor_enabled`, `start_recording`).

- **Tool routing**: CLI/scripts/APIs first -> Playwright/browser tools for web DOM -> `cua-driver` for desktop GUI apps without APIs or cursor-annotated recordings.
- **Preflight**: call `check_permissions` before the first desktop action to confirm Accessibility and Screen Recording are granted.
- **Batch & inspect**: bundle 3–5 deterministic steps into `run_steps`; use `list_windows` and `get_window_state` to inspect state.
- **Operational boundaries**:
  1. **Scrolling**: Electron/Chrome long-list background `scroll` can drop events; briefly `bring_to_front`, scroll, and yield focus, or use `PageDown` / bottom-element click.
  2. **Chinese input**: never use `type_text` for long Chinese text (IME corruption); write via `clipboard_write` and paste with `hotkey` (`Cmd+V`).
  3. **Long tasks (>20 min)**: split into short turns and poll `get_window_state` or output file size every 10–12 min, creating a fresh session if expired cleanly.
  4. **Privacy boundary**: never inspect, capture, or automate financial, payment, password/credential, or private chat windows.
