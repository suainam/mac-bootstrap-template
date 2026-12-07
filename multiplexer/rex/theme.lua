-- Catppuccin Mocha terminal theme (matches Ghostty config).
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

local function apply_mocha(block_id)
    if not block_id or block_id == "" then return end
    rex.call("block.invoke", {
        block_id = block_id,
        action = "com.superlogical.terminal.set_theme",
        args = catppuccin_mocha,
    })
end

rex.action {
    name = "apply_catppuccin_mocha",
    title = "Apply Catppuccin Mocha Theme",
    run = function(ctx)
        apply_mocha(ctx.block_id)
    end,
}
