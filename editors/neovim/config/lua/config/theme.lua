-- Sync Neovim appearance with ~/.config/theme-mode (written by theme-mode.sh).
-- Falls back to the macOS appearance when the shared state file is absent.
local M = {}
local uv = vim.uv or vim.loop
local state_file = vim.fn.expand("~/.config/theme-mode")
local watcher
local timer

local function read_mode()
  local ok, lines = pcall(vim.fn.readfile, state_file)
  if ok and lines and (lines[1] == "light" or lines[1] == "dark") then
    return lines[1]
  end
  local out = vim.fn.system({ "defaults", "read", "-g", "AppleInterfaceStyle" })
  if vim.v.shell_error == 0 and out:match("Dark") then
    return "dark"
  end
  return "light"
end

local function apply()
  local mode = read_mode()
  if vim.o.background ~= mode then
    vim.o.background = mode
    if package.loaded["catppuccin"] then
      pcall(vim.cmd.colorscheme, "catppuccin")
    end
  end
end

local function watch()
  if watcher then return end
  local dir = vim.fn.fnamemodify(state_file, ":h")
  local ok, handle = pcall(uv.new_fs_event)
  if not ok or not handle then return end
  watcher = handle
  local started = pcall(function()
    watcher:start(dir, {}, function()
      if timer then timer:stop() end
      timer = timer or uv.new_timer()
      timer:start(50, 0, vim.schedule_wrap(function()
        apply()
      end))
    end)
  end)
  if not started then
    watcher:close()
    watcher = nil
  end
end

function M.setup()
  apply()
  watch()
  vim.api.nvim_create_autocmd({ "VimResume", "FocusGained" }, {
    callback = apply,
  })
end

return M
