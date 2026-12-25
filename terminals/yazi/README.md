# Yazi

Terminal file manager configuration, linked into `~/.config/yazi/` file by file
so `ya pkg` can manage plugins/flavors locally without modifying this repo.

## Install / refresh

```bash
bash template/terminals/yazi/install.sh
```

The install script links:

- `yazi.toml` -> `~/.config/yazi/yazi.toml`
- `keymap.toml` -> `~/.config/yazi/keymap.toml`
- `theme.toml` -> `~/.config/yazi/theme.toml`
- `init.lua` -> `~/.config/yazi/init.lua`

The template installer runs this script automatically.

## What is configured

- Catppuccin Mocha theme matching Neovim and Ghostty
- natural sort, directories first, `size_and_mtime` line mode (via `init.lua`)
- text files open in `nvim` (`edit` opener), including `*.sql`, `*.py`, `*.md`,
  `*.html` via appended open rules
- spreadsheets (`*.xlsx`, `*.xls`, `*.xlsm`, `*.xlsb`, `*.csv`) open in
  WPS Office (`wps` opener, `open -a wpsoffice`) instead of the generic handler
- `g w` jumps to `~/work`, `g p` jumps to `~/work/projects`
- `g r` reveals the hovered file in its parent directory (works in search
  results too; yazi `reveal` action via `ya emit`, keeps the file highlighted)
- `g z` (and default `Z`) opens the zoxide directory picker backed by the same
  database as zsh `z`; `init.lua` enables `update_db` so yazi `cd`s are
  recorded there too
- `l` uses `smart-enter`: enters a hovered directory or opens a hovered file
- `T` toggles max-preview via `toggle-pane`
- `<F5>` reloads the current theme/flavor (use after an external day/night switch
  if yazi has not already picked up the terminal background change)
- `theme.toml` uses `[flavor] dark = "catppuccin-mocha"` and
  `light = "catppuccin-latte"` for automatic light/dark switching with the
  terminal background
- `y`/`x` also write the selected files to the macOS clipboard via
  `clipboard.yazi`; `<C-p>` pastes files from the system clipboard
 - CSV/TSV/Parquet/DuckDB previews use `duckdb.yazi` (needs the `duckdb` CLI);
   `H`/`L` scroll table columns (overrides history back/forward); opening XLSX
   still launches WPS Office
 - `*.xlsx`/`*.xlsm` previews use the local `xlsx-preview.yazi` plugin
   (`/usr/bin/python3` + stdlib, first sheet only, streamed up to 200 rows x 80
   columns). Corporate DLP (`CorpLink` EDLP, `%TSD-Header-###%` container) only
   decrypts for whitelisted processes: Python is whitelisted, GDAL/duckdb is
   not, so `st_read()` fails on those workbooks while the Python previewer works.
- hidden files are hidden by default; press `.` to toggle

## Keys

Vim-style navigation:

- `j`/`k` move, `h` parent directory, `l` enter directory, `H`/`L` back/forward
- `gg` top, `G` bottom, `<C-u>`/`<C-d>` half-page scroll

Search / filter:

- `/` find next file in the current directory, `?` previous, `n`/`N` next/prev
- `f` filter the current directory listing interactively
- `s` search files by name via `fd`, `S` search file contents via `rg`
- `z` jump via `fzf` plugin, `Z` jump via `zoxide` plugin

File operations:

- `Enter` / `o` open, `O` open with menu, `<Tab>` spot file info
- `y` yank/copy, `x` yank/cut, `p` paste, `P` force paste, `Y` cancel yank
- `d` trash, `D` delete permanently, `a` create, `r` rename, `;` shell command
- `Space` toggle selection, `v` visual selection mode, `<C-a>` select all
- `cc` copy path, `cf` copy filename, `cd` copy dirpath
- `w` task manager, `~` or `<F1>` help, `q` quit

## Neovim integration

In Neovim, `yazi.nvim` is configured in
`template/editors/neovim/config/lua/plugins/yazi.lua`:

- `Space y`: open yazi at the current file (or directory of current file)
- `Space Y`: open yazi in Neovim's working directory
- inside yazi opened from Neovim:
  - `<C-v>` / `<C-x>` open selected file(s) in vertical / horizontal split
  - `<C-t>` open in new tab
  - `<C-s>` grep in current directory via Snacks picker
  - `<C-g>` search and replace via grug-far
  - `<C-y>` copy relative path (computed with plenary, no `grealpath` needed)
  - `<C-q>` send selected files to quickfix list
  - `<Tab>` jump to the directory of the next open Neovim buffer
  - `<C-\>` change Neovim's cwd to the directory yazi landed on
  - `<F1>` show yazi.nvim keymap help
