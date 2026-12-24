-- Catppuccin terminal themes (matches Yazi and Neovim).
local catppuccin_mocha = {
    background = "#1e1e2e",
    foreground = "#cdd6f4",
    cursor = "#f5e0dc",
    scheme = "dark",
    palette = {
        "0=#45475a",
        "1=#f38ba8",
        "2=#a6e3a1",
        "3=#f9e2af",
        "4=#89b4fa",
        "5=#f5c2e7",
        "6=#94e2d5",
        "7=#bac2de",
        "8=#585b70",
        "9=#f38ba8",
        "10=#a6e3a1",
        "11=#f9e2af",
        "12=#89b4fa",
        "13=#f5c2e7",
        "14=#94e2d5",
        "15=#a6adc8",
    },
}

local catppuccin_latte = {
    background = "#eff1f5",
    foreground = "#4c4f69",
    cursor = "#dc8a78",
    scheme = "light",
    palette = {
        "0=#5c5f77",
        "1=#d20f39",
        "2=#40a02b",
        "3=#df8e1d",
        "4=#1e66f5",
        "5=#ea76cb",
        "6=#179299",
        "7=#acb0be",
        "8=#6c6f85",
        "9=#d20f39",
        "10=#40a02b",
        "11=#df8e1d",
        "12=#1e66f5",
        "13=#ea76cb",
        "14=#179299",
        "15=#bcc0cc",
    },
}

local catppuccin = {
    dark = catppuccin_mocha,
    light = catppuccin_latte,
}

local function apply_theme(block_id, mode)
    if not block_id or block_id == "" then return end
    local theme = catppuccin[mode] or catppuccin_mocha
    rex.call("block.invoke", {
        block_id = block_id,
        action = "com.superlogical.terminal.set_theme",
        args = theme,
    })
end

rex.action {
    name = "apply_catppuccin",
    title = "Apply Catppuccin Theme",
    args = { mode = "string?" },
    run = function(ctx, args)
        apply_theme(ctx.block_id, args.mode or "dark")
    end,
}

rex.action {
    name = "apply_catppuccin_mocha",
    title = "Apply Catppuccin Mocha Theme",
    run = function(ctx)
        apply_theme(ctx.block_id, "dark")
    end,
}

rex.action {
    name = "apply_catppuccin_latte",
    title = "Apply Catppuccin Latte Theme",
    run = function(ctx)
        apply_theme(ctx.block_id, "light")
    end,
}
