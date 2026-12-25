---@type LazySpec
return {
  -- LazyVim 基础树解析器已包含 python / markdown / markdown_inline / html，
  -- lang.python 与 lang.sql 额外补充对应解析器；这里只补 HTML 内嵌 CSS 所需。
  {
    "nvim-treesitter/nvim-treesitter",
    opts = { ensure_installed = { "css" } },
  },
  -- HTML / CSS 语言服务（nvim-lspconfig + mason 自动安装 html-lsp / css-lsp）
  {
    "neovim/nvim-lspconfig",
    opts = {
      servers = {
        html = {},
        cssls = {},
      },
    },
  },
  -- MaxCompute (ODPS) SQL 没有对应 sqlfluff 方言，ansi/hive 都会误报；
  -- 默认关闭 sqlfluff 的 lint 与格式化，ODPS SQL 由项目自身的静态检查脚本把关。
  {
    "mfussenegger/nvim-lint",
    opts = function(_, opts)
      opts.linters_by_ft = opts.linters_by_ft or {}
      for _, ft in ipairs({ "sql", "mysql", "plsql" }) do
        opts.linters_by_ft[ft] = nil
      end
      -- markdownlint 默认 MD013 等规则会刷屏中文/长行文档，按需手动运行
      opts.linters_by_ft.markdown = nil
      opts.linters_by_ft["markdown.mdx"] = nil
    end,
  },
  {
    "stevearc/conform.nvim",
    opts = function(_, opts)
      opts.formatters_by_ft = opts.formatters_by_ft or {}
      for _, ft in ipairs({ "sql", "mysql", "plsql" }) do
        opts.formatters_by_ft[ft] = nil
      end
    end,
  },
}
