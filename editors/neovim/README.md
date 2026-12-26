# Neovim / LazyVim

`template/editors/neovim/config/` is a repo-managed LazyVim config.

## What this setup does

- Uses `LazyVim` as the base distribution
- Uses Catppuccin in `auto` mode. Neovim selects Latte for a light background and Mocha for a dark background.
- Integrates pane navigation with `tmux` via `Option-h/j/k/l`
- Uses a dedicated `uv`-managed Python host for Neovim providers:
  - `~/.local/share/neovim-python/bin/python`
- Disables unused `node` / `ruby` / `perl` providers to reduce healthcheck noise
- Suppresses spell checking for prose filetypes (`markdown`, `text`, `typst`,
  `gitcommit`, ...) so Chinese text, code identifiers and proper nouns are not
  flagged. The `NoSpellForDocs` augroup lives in `config/autocmds.lua`: LazyVim's
  `wrap_spell` group re-enables spell after user config runs, so `options.lua`
  alone is not enough.

`tests/test_neovim_config.py::test_neovim_disables_spell_for_markdown` guards
this: it asserts the autocmd is present in `autocmds.lua` and absent from
`options.lua`, so moving it back fails the machine suite.

## Install / refresh

From the repo root:

```bash
bash template/editors/neovim/install.sh
```

What it does:

- links `~/.config/nvim` to `template/editors/neovim/config`
- creates the dedicated Python host with `uv`
- installs `pynvim`
- runs `:Lazy sync`

## AI support

This setup includes `CodeCompanion.nvim` with an `openai_compatible` adapter.

Default behavior:

- adapter name: `openai_compat`
- provider type: `OpenAI-compatible`
- no fallback to OpenAI official API
- runtime config should come from private repo config

For this repo, a more robust private override is supported via:

`private/editors/neovim/ai.lua`

Example:

```lua
return {
  ["api" .. "_key"] = "...",
  base_url = "https://example.com/v1",
  model = "mimo-v2.5-pro",
}
```

This avoids relying on shell startup env when Neovim is launched from GUI tools or tmux restore flows.

Useful keys:

- `Space a a`: action palette
- `Space a c`: toggle AI chat
- visual `Space a s`: send selection to chat
- insert `Ctrl-y`: accept current AI prediction reliably across terminals
- insert `Option-y`: accept current AI prediction
- insert `Option-l`: accept one line from current AI prediction
- insert `Option-]`: next AI prediction / trigger manually
- insert `Option-[`: previous AI prediction
- insert `Option-e`: dismiss current AI prediction

Useful commands:

```vim
:CodeCompanionActions
:CodeCompanionChat Toggle
:CodeCompanion explain this function
:Minuet virtualtext toggle
```

For automatic prediction, this setup also includes `minuet-ai.nvim`.

Behavior:

- insert mode auto-triggers AI prediction on most code filetypes
- `markdown`, `text`, `help`, `gitcommit`, `neo-tree`, `oil`, and `TelescopePrompt` are excluded
- prediction uses the same private `ai.lua` runtime config as chat/edit
- chat/edit stays on `CodeCompanion.nvim`; auto prediction stays on `Minuet`

## Clipboard best practice

This setup intentionally uses:

```lua
vim.opt.clipboard = vim.env.SSH_CONNECTION and "" or "unnamedplus"
```

Why:

- local macOS session:
  - use `unnamedplus`
  - yanks/pastes sync with the system clipboard by default
- SSH session:
  - do not force the local clipboard provider
  - let terminal / `tmux` / `OSC52` handle clipboard flow

For this repo's terminal stack, clipboard works best as a layered setup:

1. Neovim local session uses `unnamedplus`
2. `tmux` keeps `set-clipboard on`
3. `tmux` copy-mode keeps `pbcopy` bindings as a macOS fallback
4. Ghostty provides terminal support for the clipboard path

Local startup also adds a yank fallback in `TextYankPost`, so normal yanks such
as `yy` and `yG` still populate the macOS clipboard even if LazyVim temporarily
defers the built-in clipboard option during startup.

Mouse capture is explicitly disabled (`vim.opt.mouse = ""`) so terminal multiplexers
(Herdr / tmux) and macOS handle pane clicking, resizing, and text selection natively.

## Daily usage

Leader key: `Space`

Useful keys:

- `Space e`: explorer / file tree
- `Space f f`: find files
- `Space f g`: grep project
- `Space /`: search current buffer
- `Space ,`: recent files
- `g d`: go to definition
- `g r`: references
- `K`: hover docs
- `Space c a`: code action
- `Space c r`: rename
- `Space g g`: open `lazygit`
- `Option-h/j/k/l`: move between Neovim splits and `tmux` panes
- `Space i p`: upload clipboard image to ImgBed (`:ImgBedPaste`, built-in SHA256 dedup & timer)
- `Space i o`: preview image under cursor using macOS QuickLook (`:ImgBedPreview`)
- `Space u m`: toggle in-buffer Markdown rich render (`:RenderMarkdown toggle`)

### Explorer sidebar and search

- `Space e` / `Space E`: toggle the left explorer sidebar (project root / cwd)
- Inside the sidebar: `j`/`k` move, `l` or `Enter` open file or expand folder,
  `h` collapse folder, `a` add, `r` rename, `d` delete, `c`/`m` copy/move,
  `y`/`p` yank/paste path, `H` toggle hidden files, `u` refresh, `?` show keys
- Filter the sidebar list: press `/` or `i` to focus the filter input, type a
  filename fragment, then `Enter` to open the selection; `Esc` or `q` closes
- `Space /` inside the sidebar: grep file contents under the selected directory
- Global pickers: `Space f f` find files, `Space f g` git files,
  `Space s g` grep project, `Space /` grep project root,
  `Space s B` grep open buffers, `Space ,` buffers, `Space f r` recent files
- Inside a picker: type to filter, `Enter` open, `Esc` close, `?` show keys,
  `Ctrl-s` split, `Ctrl-v` vertical split, `Ctrl-t` new tab

## Language support

Enabled via `config/lazyvim.json` extras and `config/lua/plugins/languages.lua`:

- Python (`lang.python`): `pyright` + `ruff` LSP, treesitter python,
  `:VenvSelect` virtualenv switcher, ruff provides formatting through LSP
- SQL (`lang.sql`): `vim-dadbod` + `vim-dadbod-ui` (`Space D` toggles DB UI),
  dadbod completion, treesitter sql. `sqlfluff` is installed but its lint and
  format are disabled for SQL: it has no MaxCompute (ODPS) dialect and reports
  false positives on ODPS syntax such as `${var}` templates and `MAX_PT`.
  MaxCompute SQL gets syntax highlighting and keyword completion; there is no
  dedicated ODPS language server. Use the project's ODPS SQL static checks
  (e.g. `odps_sql_linter.py`) for MaxCompute-specific validation
- Markdown (`lang.markdown`): `marksman` LSP, prettier formatting,
  `Space c p` Markdown preview, in-buffer render via `Space u m`.
  `markdownlint-cli2` is installed but lint is disabled for Markdown by
  default because MD013 and related rules are noisy for long Chinese lines
- HTML / CSS (`languages.lua`): `html` and `cssls` LSP, treesitter html/css
- Formatting (`formatting.prettier`): prettier for HTML/CSS/Markdown/JSON/YAML

AI coding with MaxCompute via `pyodps` uses the normal Python support above.

## Health checks

Useful commands:

```vim
:checkhealth
:checkhealth vim.provider
:checkhealth lazy
:checkhealth conform
:checkhealth grug-far
```

Expected state:

- local use should prefer `unnamedplus`
- remote SSH use may leave clipboard routing to `OSC52`
- `mason`, `which-key`, and some image-related checks may still show informational warnings if optional runtimes are not installed

## Files

- `config/init.lua`: startup globals that must be set before plugin load
- `config/lua/config/options.lua`: Neovim options
- `config/lua/config/keymaps.lua`: small local keymap overrides
- `config/lua/plugins/ai.lua`: AI assistant via `CodeCompanion.nvim`
- `config/lua/plugins/ai-completion.lua`: automatic AI prediction via `minuet-ai.nvim`
- `config/lua/plugins/core.lua`: core LazyVim overrides
- `config/lua/plugins/tooling.lua`: tooling/healthcheck noise reduction overrides
- `config/lua/plugins/languages.lua`: HTML/CSS LSP, CSS parser, ODPS SQL and Markdown lint noise overrides
- `config/lua/plugins/imgbed.lua`: CloudFlare-ImgBed clipboard image uploader via `pngpaste` and async `curl`
- `config/lua/plugins/markdown.lua`: In-buffer Markdown rich rendering via `render-markdown.nvim`
- `config/lazyvim.json`: LazyVim metadata file
