---@type LazySpec
return {
  "mikavilpas/yazi.nvim",
  version = "*",
  event = "VeryLazy",
  dependencies = {
    { "nvim-lua/plenary.nvim", lazy = true },
  },
  keys = {
    {
      "<leader>y",
      mode = { "n", "v" },
      "<cmd>Yazi<cr>",
      desc = "Open yazi at the current file",
    },
    {
      "<leader>Y",
      "<cmd>Yazi cwd<cr>",
      desc = "Open yazi in Neovim's working directory",
    },
  },
  ---@type YaziConfig | {}
  opts = {
    open_for_directories = false,
    change_neovim_cwd_on_close = false,
    floating_window_scaling_factor = 0.9,
    yazi_floating_window_border = "rounded",
    keymaps = {
      show_help = "<f1>",
    },
    integrations = {
      grep_in_directory = "snacks.picker",
      grep_in_selected_files = "snacks.picker",
      resolve_relative_path_implementation = function(args)
        local Path = require("plenary.path")
        local source = Path:new(args.source_dir)
        local base = source:is_dir() and args.source_dir or source:parent().filename
        return Path:new(args.selected_file):make_relative(base)
      end,
    },
    log_level = vim.log.levels.OFF,
  },
  init = function()
    vim.g.loaded_netrwPlugin = 1
  end,
}
